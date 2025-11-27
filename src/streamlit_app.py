import os
import json
import streamlit as st

# HF token must be set in environment before starting the app
HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    st.error("HF_TOKEN environment variable is not set. "
             "Set it in the terminal before running: export HF_TOKEN=... ")
    st.stop()

from core_agent import run_pipeline  # import AFTER token check


st.set_page_config(page_title="Multi-Modal Content Strategy Agent", layout="wide")

st.title("🧠 Multi-Modal Content Strategy Agent (HF + Azure ML)")

st.markdown(
    """
Enter a campaign topic and a short description of your visual (the image).
The agent will:
1. Analyze topic + visual.
2. Pull recent web trends.
3. Generate audience persona, tweets, blog concept, and video script.
"""
)

with st.form("input_form"):
    topic = st.text_area(
        "Campaign topic",
        placeholder="Example: Launch of an eco-friendly, reusable coffee cup brand targeting young professionals in big cities.",
        height=120,
    )
    visual_desc = st.text_area(
        "Describe your visual (image)",
        placeholder=(
            "Example: Close-up of a matte reusable coffee cup in earthy green and beige "
            "on a wooden desk with a laptop and notebook nearby, soft natural light, "
            "minimalist and modern style."
        ),
        height=120,
    )
    submitted = st.form_submit_button("Generate strategy")

if submitted:
    if not topic.strip():
        st.error("Topic is required.")
    elif not visual_desc.strip():
        st.error("Visual description is required.")
    else:
        with st.spinner("Thinking..."):
            result = run_pipeline(topic.strip(), visual_desc.strip())

        topic_semantics = result["topic_semantics"]
        visual_aesthetic = result["visual_aesthetic"]
        web_insight = result["web_insight"]
        strategy = result["strategy"]

        # Layout: 3 columns
        col1, col2, col3 = st.columns(3)

        # --- Column 1: topic + visual ---
        with col1:
            st.subheader("Topic semantics")
            st.json(topic_semantics)

            st.subheader("Visual aesthetic")
            st.json(visual_aesthetic)

        # --- Column 2: web insight + audience ---
        with col2:
            st.subheader("Web insight (trends)")
            st.write(web_insight["summary"])
            st.markdown("**Key trends:**")
            for t in web_insight.get("key_trends", []):
                st.markdown(f"- {t}")
            st.markdown(f"**Sentiment:** {web_insight.get('sentiment', '')}")
            if web_insight.get("sources"):
                st.markdown("**Sources:**")
                for url in web_insight["sources"]:
                    st.markdown(f"- [{url}]({url})")

            st.subheader("Audience persona")
            aud = strategy["audience"]
            st.markdown(f"**Name:** {aud['name']}")
            st.markdown(f"**Demographics:** {aud['demographics']}")
            st.markdown(f"**Psychographics:** {aud['psychographics']}")
            st.markdown("**Needs:**")
            for n in aud.get("needs", []):
                st.markdown(f"- {n}")
            st.markdown("**Channels:**")
            for ch in aud.get("channels", []):
                st.markdown(f"- {ch}")

        # --- Column 3: tweets + blog + video ---
        with col3:
            st.subheader("Tweets (3)")
            for i, tw in enumerate(strategy.get("tweets", []), start=1):
                st.markdown(f"**Tweet {i}:** {tw}")

            st.subheader("Blog concept")
            st.markdown(f"**Title:** {strategy['blog_title']}")
            st.markdown("**Outline:**")
            for sec in strategy.get("blog_outline", []):
                st.markdown(f"- {sec}")
            st.markdown("**Summary:**")
            st.write(strategy["blog_summary"])

            st.subheader("Video script")
            st.markdown(f"**Title:** {strategy['video_script_title']}")
            st.markdown("**Scenes:**")
            for scene in strategy.get("video_script_scenes", []):
                st.markdown(f"- {scene}")

        # Raw JSON (optional)
        with st.expander("Raw JSON output"):
            st.code(json.dumps(result, indent=2), language="json")
