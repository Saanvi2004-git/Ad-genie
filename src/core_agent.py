import os
import json
from typing import List, Dict, Any

import requests
from huggingface_hub import InferenceClient
from duckduckgo_search import DDGS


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
- A human-written description of an image (objects, colors, mood, style).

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

    user_content = f"TOPIC:\n{topic}\n\nIMAGE_DESCRIPTION:\n{visual_description}\n"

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
        # Return empty list if search fails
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
        data = json.loads(text)
    except json.JSONDecodeError:
        print("Raw model output (expected JSON):")
        print(text)
        # Fallback response
        data = {
            "summary": f"Analysis for {query}: Unable to fetch current trends.",
            "key_trends": ["General market interest"],
            "sentiment": "neutral",
            "sources": []
        }
    except Exception as e:
        print(f"Error generating web insight: {e}")
        # Fallback response
        data = {
            "summary": f"Analysis for {query}: Limited data available.",
            "key_trends": ["Topic requires further research"],
            "sentiment": "neutral",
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

def run_pipeline(topic: str, visual_description: str) -> Dict[str, Any]:
    """
    Full pipeline:

    1) Analyze topic + visual_description -> topic_semantics, visual_aesthetic
    2) Build web_insight based on main_theme + subthemes
    3) Generate content strategy from those three blocks

    Returns dict:
    {
      "topic_semantics": ...,
      "visual_aesthetic": ...,
      "web_insight": ...,
      "strategy": ...
    }
    """
    analysis = analyze_topic_and_visual(topic, visual_description)
    topic_semantics = analysis["topic_semantics"]
    visual_aesthetic = analysis["visual_aesthetic"]

    # Build query from semantics
    main_theme = topic_semantics.get("main_theme", "")
    subthemes = topic_semantics.get("subthemes", [])
    query = (main_theme + " " + " ".join(subthemes)).strip()

    web_insight = build_web_insight(query or main_theme)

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
    }