import os
import json
import base64
from typing import List, Dict, Any, Optional
from io import BytesIO

import requests
from huggingface_hub import InferenceClient
from duckduckgo_search import DDGS
from PIL import Image


# =========  GLOBAL CLIENT  =========

HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    raise RuntimeError(
        "HF_TOKEN environment variable is not set. "
        "Set it in your notebook / environment before importing core_agent."
    )

# Text generation client
hf_client = InferenceClient(
    model="meta-llama/Meta-Llama-3-8B-Instruct",
    token=HF_TOKEN,
)


# =========  VISION MODEL INTEGRATION  =========

def analyze_image_with_vision_model(
    image_bytes: bytes, 
    model_name: str = "Salesforce/blip2-opt-2.7b"
) -> str:
    """
    Analyzes an image using a vision model from Hugging Face.
    
    Args:
        image_bytes: Raw image bytes
        model_name: HF model to use (default: BLIP-2)
        
    Returns:
        str: Detailed description of the image
    """
    try:
        # Open and validate image
        image = Image.open(BytesIO(image_bytes))
        
        # Convert to RGB if needed (some models require RGB)
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # Resize if too large (to avoid timeout/memory issues)
        max_size = 1024
        if max(image.size) > max_size:
            ratio = max_size / max(image.size)
            new_size = tuple(int(dim * ratio) for dim in image.size)
            image = image.resize(new_size, Image.Resampling.LANCZOS)
        
        # Convert to bytes for API
        buffered = BytesIO()
        image.save(buffered, format="JPEG")
        img_bytes = buffered.getvalue()
        
        # Call Hugging Face Inference API
        API_URL = f"https://api-inference.huggingface.co/models/{model_name}"
        headers = {"Authorization": f"Bearer {HF_TOKEN}"}
        
        response = requests.post(API_URL, headers=headers, data=img_bytes, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            
            # Handle different response formats
            if isinstance(result, list) and len(result) > 0:
                # BLIP-2 format
                description = result[0].get("generated_text", "")
            elif isinstance(result, dict):
                # Alternative format
                description = result.get("generated_text", result.get("caption", ""))
            else:
                description = str(result)
            
            # Enhance description with additional context
            enhanced_desc = f"Product image showing: {description.strip()}"
            
            # Add image properties
            enhanced_desc += f"\nImage dimensions: {image.size[0]}x{image.size[1]} pixels"
            
            return enhanced_desc
            
        elif response.status_code == 503:
            # Model is loading
            return "Vision model is currently loading. Using fallback description: A product image suitable for marketing purposes."
        else:
            error_msg = response.json().get("error", "Unknown error")
            print(f"Vision API error ({response.status_code}): {error_msg}")
            return "Unable to analyze image automatically. Please provide manual description."
            
    except Exception as e:
        print(f"Error in vision analysis: {e}")
        return f"Error analyzing image: {str(e)}. Please provide manual description."


# =========  STEP 1: TOPIC + VISUAL ANALYSIS  =========

def analyze_topic_and_visual(topic: str, visual_description: str) -> Dict[str, Any]:
    """
    Returns a dict with:
      - topic_semantics
      - visual_aesthetic
    """
    system_prompt = """
You are a marketing strategist and multimodal analyst.

You receive:
- A text topic description.
- A description of an image (objects, colors, mood, style).

Based ONLY on this information, produce a JSON object:

{
  "topic_semantics": {
    "main_theme": "short core idea",
    "subthemes": ["subtheme1", "subtheme2"],
    "brand_tone": "e.g. playful, premium, minimalist, bold",
    "constraints": ["important constraint 1", "important constraint 2"]
  },
  "visual_aesthetic": {
    "colors": ["key color 1", "key color 2"],
    "style_keywords": ["minimalist", "organic", "urban", "luxury", ...],
    "mood": "short sentence describing emotional mood"
  }
}

Rules:
- Output MUST be valid JSON.
- No extra text, no explanations, no comments.
- If visual description is missing/generic, infer from topic.
"""

    user_content = f"TOPIC:\n{topic}\n\nIMAGE_DESCRIPTION:\n{visual_description}\n"

    try:
        completion = hf_client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            max_tokens=600,
        )

        text = completion.choices[0].message.content.strip()
        
        # Clean potential markdown code blocks
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()
        elif text.startswith("```"):
            text = text.replace("```", "").strip()

        data = json.loads(text)
        
    except json.JSONDecodeError as e:
        print("Raw model output (expected JSON):")
        print(text)
        # Fallback response
        data = {
            "topic_semantics": {
                "main_theme": topic[:50],
                "subthemes": ["general marketing", "product promotion"],
                "brand_tone": "professional",
                "constraints": ["target audience alignment"]
            },
            "visual_aesthetic": {
                "colors": ["neutral", "brand-appropriate"],
                "style_keywords": ["clean", "modern"],
                "mood": "engaging and professional"
            }
        }

    return data


# =========  STEP 2: WEB INTELLIGENCE  =========

def fetch_news_snippets(query: str, max_results: int = 5) -> List[str]:
    """
    Use DuckDuckGo news to get short snippets and URLs.
    """
    snippets: List[str] = []
    try:
        with DDGS() as ddgs:
            results = ddgs.news(query, max_results=max_results)
            for r in results:
                title = r.get("title") or ""
                body = r.get("body") or ""
                url = r.get("url") or ""
                snippets.append(
                    f"Title: {title}\nSnippet: {body}\nURL: {url}"
                )
    except Exception as e:
        print(f"Error fetching news: {e}")
        snippets = []
    return snippets


def build_web_insight(query: str) -> Dict[str, Any]:
    """
    Summarize recent news into:

    {
      "summary": "...",
      "key_trends": ["...", "..."],
      "sentiment": "positive/mixed/negative",
      "sources": ["url1", "url2", ...]
    }
    """
    try:
        snippets = fetch_news_snippets(query, max_results=5)
        text_block = "\n\n".join(snippets) if snippets else "NO_RESULTS"
    except Exception as e:
        print(f"Error in web search: {e}")
        text_block = "NO_RESULTS"
        snippets = []

    system_prompt = """
You are an analyst for digital marketing.

Input: a topic query and some recent news snippets (title, short body, URL).

Output a JSON object:

{
  "summary": "3-5 sentence overview of what is going on in this space.",
  "key_trends": ["clear, short trend 1", "clear, short trend 2"],
  "sentiment": "overall sentiment: positive / mixed / negative",
  "sources": ["url1", "url2", ...]
}

Rules:
- Make it concise and practical for a marketing team.
- 'sources' should just be URLs you see in the snippets (or empty list if none).
- Output MUST be valid JSON, no extra text.
- If NO_RESULTS, still provide general insights about the topic.
"""

    user_prompt = f"TOPIC QUERY:\n{query}\n\nNEWS SNIPPETS:\n{text_block}"

    try:
        completion = hf_client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=600,
        )

        text = completion.choices[0].message.content.strip()
        
        # Clean markdown
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()
        elif text.startswith("```"):
            text = text.replace("```", "").strip()
            
        data = json.loads(text)
        
    except (json.JSONDecodeError, Exception) as e:
        print(f"Error generating web insight: {e}")
        # Fallback response
        data = {
            "summary": f"Current market analysis for {query}: Limited real-time data available. General interest in sustainable and innovative solutions continues to grow.",
            "key_trends": ["Sustainability focus", "Digital engagement", "Consumer awareness"],
            "sentiment": "positive",
            "sources": []
        }

    return data


# =========  STEP 3: STRATEGY GENERATION  =========

def generate_content_strategy(
    topic_semantics: Dict[str, Any],
    visual_aesthetic: Dict[str, Any],
    web_insight: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Use the LLM to generate:
    - audience persona
    - 3 tweets
    - blog concept + outline + summary
    - short video script
    Return as JSON dict.
    """
    system_prompt = """
You are a senior digital marketing strategist.

You receive:
1) topic_semantics
2) visual_aesthetic
3) web_insight (summary, key_trends, sentiment, sources)

Your task: produce a SINGLE JSON object:

{
  "audience": {
    "name": "short persona label",
    "demographics": "age range, location, profession/interests",
    "psychographics": "values, motivations, lifestyle",
    "needs": ["need1", "need2"],
    "channels": ["X/Twitter", "Instagram Reels", "LinkedIn", ...]
  },
  "tweets": [
    "Tweet 1 (max 260 chars, 1-3 hashtags)",
    "Tweet 2 ...",
    "Tweet 3 ..."
  ],
  "blog_title": "catchy blog title",
  "blog_outline": [
    "Section 1 title",
    "Section 2 title",
    "Section 3 title"
  ],
  "blog_summary": "150-250 word summary.",
  "video_script_title": "Short title for 30-60s promo video",
  "video_script_scenes": [
    "Scene 1: visual + voiceover line.",
    "Scene 2: ...",
    "Scene 3: ... (end with clear CTA)"
  ]
}

Rules:
- Use the topic and visual aesthetic to decide tone, mood, and message.
- Ground the ideas in the web_insight trends when relevant.
- Output MUST be valid JSON. No extra text, no comments.
"""

    payload = {
        "topic_semantics": topic_semantics,
        "visual_aesthetic": visual_aesthetic,
        "web_insight": web_insight,
    }

    user_prompt = json.dumps(payload, ensure_ascii=False, indent=2)

    try:
        completion = hf_client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=1200,
        )

        text = completion.choices[0].message.content.strip()
        
        # Clean markdown
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()
        elif text.startswith("```"):
            text = text.replace("```", "").strip()
            
        data = json.loads(text)
        
    except (json.JSONDecodeError, Exception) as e:
        print(f"Error generating strategy: {e}")
        # Fallback strategy
        data = {
            "audience": {
                "name": "Target Consumer",
                "demographics": "25-45, urban professionals",
                "psychographics": "Value-driven, quality-conscious",
                "needs": ["Practical solutions", "Trust and transparency"],
                "channels": ["Instagram", "Twitter/X", "LinkedIn"]
            },
            "tweets": [
                f"Discover the future of {topic_semantics.get('main_theme', 'innovation')}! #Innovation #Quality",
                "Join thousands who've made the switch. Your journey starts here. #Sustainability",
                "Why settle for ordinary? Experience the difference today. #Premium"
            ],
            "blog_title": f"Why {topic_semantics.get('main_theme', 'This Product')} is Changing the Game",
            "blog_outline": ["Introduction", "Key Benefits", "Customer Success Stories", "Getting Started"],
            "blog_summary": "An in-depth look at how innovation meets practicality in modern solutions.",
            "video_script_title": "The Future is Here",
            "video_script_scenes": [
                "Scene 1: Product showcase with upbeat music",
                "Scene 2: Real customer testimonials",
                "Scene 3: Call to action - Visit our website today"
            ]
        }

    return data


# =========  STEP 4: TOP-LEVEL PIPELINE  =========

def run_pipeline(
    topic: str, 
    visual_description: Optional[str] = None,
    image_bytes: Optional[bytes] = None
) -> Dict[str, Any]:
    """
    Full pipeline with vision support:

    1) If image_bytes provided: Use vision model to generate description
    2) Analyze topic + visual_description -> topic_semantics, visual_aesthetic
    3) Build web_insight based on main_theme + subthemes
    4) Generate content strategy from those three blocks

    Args:
        topic: Text description of the campaign
        visual_description: Manual image description (fallback)
        image_bytes: Raw image bytes for vision analysis
        
    Returns dict:
    {
      "topic_semantics": ...,
      "visual_aesthetic": ...,
      "web_insight": ...,
      "strategy": ...,
      "vision_used": bool
    }
    """
    vision_used = False
    final_visual_desc = visual_description or "Generic product image"
    
    # Step 1: Vision Analysis (if image provided)
    if image_bytes:
        try:
            vision_description = analyze_image_with_vision_model(image_bytes)
            if vision_description and "Error" not in vision_description:
                final_visual_desc = vision_description
                vision_used = True
                print(f"✓ Vision analysis complete: {vision_description[:100]}...")
            else:
                print(f"⚠ Vision analysis failed, using fallback")
        except Exception as e:
            print(f"⚠ Vision error: {e}, using fallback description")
    
    # Step 2: Topic + Visual Analysis
    analysis = analyze_topic_and_visual(topic, final_visual_desc)
    topic_semantics = analysis.get("topic_semantics", {})
    visual_aesthetic = analysis.get("visual_aesthetic", {})

    # Step 3: Web Intelligence
    main_theme = topic_semantics.get("main_theme", "")
    subthemes = topic_semantics.get("subthemes", [])
    query = (main_theme + " " + " ".join(subthemes)).strip()

    web_insight = build_web_insight(query or main_theme)

    # Step 4: Content Strategy
    strategy = generate_content_strategy(
        topic_semantics=topic_semantics,
        visual_aesthetic=visual_aesthetic,
        web_insight=web_insight,
    )

    return {
        "topic_semantics": topic_semantics,
        "visual_aesthetic": visual_aesthetic,
        "web_insight": web_insight,
        "strategy": strategy,
        "vision_used": vision_used,
        "vision_description": final_visual_desc if vision_used else None
    }