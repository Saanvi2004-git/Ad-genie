import os
import json
from typing import List, Dict, Any

import requests
from huggingface_hub import InferenceClient
from duckduckgo_search import DDGS

from PIL import Image
import io
import base64

def analyze_image(image_bytes: bytes, model_name: str = "Salesforce/blip2-opt-2.7b") -> str:
    """
    Analyze product image using vision-language model.
    
    Args:
        image_bytes: Raw image bytes (from file upload)
        model_name: HuggingFace model ID
    
    Returns:
        Detailed product description string
    """
    try:
        # Convert bytes to PIL Image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Resize if too large (to save API bandwidth)
        max_size = (1024, 1024)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Convert to RGB if necessary
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # Create detailed marketing-focused prompt
        prompt = """Analyze this product image for creating a marketing campaign.

Describe in detail:
1. Product Category: What type of product is this? (electronics, fashion, home goods, etc.)
2. Visual Design: Colors, materials, shapes, textures you observe
3. Style Aesthetic: Modern, vintage, minimalist, luxury, casual, professional, playful, etc.
4. Brand Positioning Signals: Does it look premium, budget-friendly, or mid-range?
5. Target Audience Indicators: Age group, gender, lifestyle, profession
6. Mood & Emotional Tone: What feelings does this product evoke? (elegant, fun, practical, aspirational, etc.)
7. Key Visual Elements: What stands out most? What catches the eye first?
8. Usage Context Clues: Where might this product be used? (office, home, outdoors, travel, etc.)

Be specific and detailed. Focus on marketing-relevant observations."""
        
        # Call HuggingFace Inference API
        client = InferenceClient(model=model_name, token=HF_TOKEN)
        
        description = client.image_to_text(image, prompt=prompt)
        
        # Post-process: ensure it's a string
        if isinstance(description, list):
            description = description[0] if description else "Unable to analyze image"
        
        return description.strip()
    
    except Exception as e:
        print(f"Error in image analysis: {e}")
        # Fallback: return generic description
        return "Product image uploaded. Unable to perform automatic analysis. Please provide manual description."


# =========  GLOBAL CLIENT  =========

HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    raise RuntimeError(
        "HF_TOKEN environment variable is not set. "
        "Set it in your notebook / environment before importing core_agent."
    )

# Single text model for everything
hf_client = InferenceClient(
    model="meta-llama/Meta-Llama-3-8B-Instruct",
    token=HF_TOKEN,
)


# =========  STEP 1: TOPIC + VISUAL ANALYSIS  =========

ddef analyze_topic_and_visual(
    topic: str, 
    visual_description: str,
    image_bytes: bytes = None,
    use_vision_model: bool = True
) -> Dict[str, Any]:
    """
    Analyze topic + visual (from image OR text description).
    
    Args:
        topic: Text description of campaign topic
        visual_description: Manual description (fallback if image fails)
        image_bytes: Raw image bytes (optional)
        use_vision_model: Whether to use AI vision (True) or manual description (False)
    
    Returns:
        Dict with topic_semantics and visual_aesthetic
    """
    # If image provided and vision enabled, analyze it
    if image_bytes and use_vision_model:
        try:
            auto_description = analyze_image(image_bytes)
            print(f"\n[VISION MODEL OUTPUT]\n{auto_description}\n")
            # Use auto-generated description
            visual_input = auto_description
        except Exception as e:
            print(f"Vision model failed: {e}. Using manual description.")
            visual_input = visual_description
    else:
        visual_input = visual_description
    
    # Rest of function unchanged from Sprint 1
    system_prompt = """
You are a marketing strategist and multimodal analyst.

You receive:
- A text topic description.
- A description of an image (either AI-generated or human-written).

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
"""

    user_content = f"TOPIC:\n{topic}\n\nIMAGE_DESCRIPTION:\n{visual_input}\n"

    completion = hf_client.chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        max_tokens=600,
    )

    text = completion.choices[0].message.content.strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        print("Raw model output (expected JSON):")
        print(text)
        raise

    return data
# =========  STEP 2: WEB INTELLIGENCE  =========

def fetch_news_snippets(query: str, max_results: int = 5) -> List[str]:
    """
    Use DuckDuckGo news to get short snippets and URLs.
    """
    snippets: List[str] = []
    with DDGS() as ddgs:
        for r in ddgs.news(query, max_results=max_results):
            title = r.get("title") or ""
            body = r.get("body") or ""
            url = r.get("url") or ""
            snippets.append(
                f"Title: {title}\nSnippet: {body}\nURL: {url}"
            )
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
    snippets = fetch_news_snippets(query, max_results=5)
    text_block = "\n\n".join(snippets) if snippets else "NO_RESULTS"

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
"""

    user_prompt = f"TOPIC QUERY:\n{query}\n\nNEWS SNIPPETS:\n{text_block}"

    completion = hf_client.chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=600,
    )

    text = completion.choices[0].message.content.strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        print("Raw model output (expected JSON):")
        print(text)
        raise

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

    completion = hf_client.chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=1200,
    )

    text = completion.choices[0].message.content.strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        print("Raw model output (expected JSON):")
        print(text)
        raise

    return data


# =========  STEP 4: TOP-LEVEL PIPELINE  =========

def run_pipeline(
    topic: str, 
    visual_description: str = None,
    image_bytes: bytes = None
) -> Dict[str, Any]:
    """
    Full pipeline with optional image upload.
    
    Priority: If image_bytes provided, use vision model. Otherwise, use visual_description.
    
    Args:
        topic: Campaign topic text
        visual_description: Manual image description (fallback)
        image_bytes: Uploaded image (preferred)
    
    Returns:
        Complete campaign strategy dict
    """
    # Determine whether to use vision model
    use_vision = image_bytes is not None
    
    # Step 1: Analyze topic + visual
    analysis = analyze_topic_and_visual(
        topic=topic,
        visual_description=visual_description or "No visual provided",
        image_bytes=image_bytes,
        use_vision_model=use_vision
    )
    
    topic_semantics = analysis["topic_semantics"]
    visual_aesthetic = analysis["visual_aesthetic"]

    # Step 2: Web intelligence (unchanged)
    main_theme = topic_semantics.get("main_theme", "")
    subthemes = topic_semantics.get("subthemes", [])
    query = (main_theme + " " + " ".join(subthemes)).strip()

    web_insight = build_web_insight(query or main_theme)

    # Step 3: Generate strategy (unchanged)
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
        "vision_used": use_vision  # Track whether vision model was used
    }