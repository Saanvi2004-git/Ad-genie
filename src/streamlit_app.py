import os
import json
import streamlit as st
from PIL import Image

# HF token check (unchanged)
HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    st.error("HF_TOKEN environment variable is not set.")
    st.stop()

from core_agent import run_pipeline

st.set_page_config(page_title="Ad Genie - Multi-Modal Marketing AI", layout="wide")

st.title("🧞‍♂️ Ad Genie: Where Marketing Meets Magic")
st.markdown("""
Upload a product image and describe your campaign. Ad Genie will:
1. 🖼️ Analyze your product image automatically
2. 🌐 Research market trends and competitors
3. ✍️ Generate tweets, blog concepts, and video scripts
""")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    use_vision = st.checkbox("Use AI Vision Model", value=True, 
                             help="Uncheck to manually describe image instead")
    
    if use_vision:
        vision_model = st.selectbox(
            "Vision Model",
            ["Salesforce/blip2-opt-2.7b", "llava-hf/llava-1.5-7b-hf"],
            help="BLIP-2 is faster, LLaVA is more accurate"
        )
    
    st.markdown("---")
    st.markdown("**Free Models Used:**")
    st.markdown("- 🧠 LLaMA-3-8B (text)")
    st.markdown("- 👁️ BLIP-2/LLaVA (vision)")
    st.markdown("- 🔍 DuckDuckGo (search)")

# Main input form
with st.form("input_form"):
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📝 Campaign Topic")
        topic = st.text_area(
            "Describe your product/campaign",
            placeholder="Example: Eco-friendly reusable coffee cup for urban professionals who care about sustainability",
            height=150,
            help="Be specific about your product, target audience, and goals"
        )
    
    with col2:
        st.subheader("🖼️ Product Image")
        uploaded_file = st.file_uploader(
            "Upload product image",
            type=["jpg", "jpeg", "png", "webp"],
            help="Clear product photos work best (max 10MB)"
        )
        
        # Show image preview
        if uploaded_file:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
    
    # Fallback manual description (only if vision disabled or no image)
    if not use_vision or not uploaded_file:
        st.subheader("✏️ Manual Image Description (Fallback)")
        visual_desc = st.text_area(
            "Describe the product image",
            placeholder="Example: Matte green reusable cup on wooden desk with laptop, minimalist style, soft natural lighting",
            height=100
        )
    else:
        visual_desc = None
    
    submitted = st.form_submit_button("✨ Generate Campaign", type="primary", use_container_width=True)

# Process when submitted
if submitted:
    if not topic.strip():
        st.error("❌ Campaign topic is required!")
    elif not uploaded_file and not visual_desc:
        st.error("❌ Please upload an image OR provide a manual description!")
    else:
        # Read image bytes if uploaded
        image_bytes = None
        if uploaded_file:
            image_bytes = uploaded_file.read()
        
        with st.spinner("🔮 Ad Genie is working its magic..."):
            # Progress bar for user feedback
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.text("🖼️ Analyzing product image...")
            progress_bar.progress(25)
            
            # Run pipeline
            result = run_pipeline(
                topic=topic.strip(),
                visual_description=visual_desc,
                image_bytes=image_bytes
            )
            
            status_text.text("🌐 Researching market trends...")
            progress_bar.progress(50)
            
            status_text.text("✍️ Generating content strategy...")
            progress_bar.progress(75)
            
            status_text.text("✅ Complete!")
            progress_bar.progress(100)
            
            # Clear progress indicators
            import time
            time.sleep(0.5)
            progress_bar.empty()
            status_text.empty()

        # Extract results
        topic_semantics = result["topic_semantics"]
        visual_aesthetic = result["visual_aesthetic"]
        web_insight = result["web_insight"]
        strategy = result["strategy"]
        vision_used = result.get("vision_used", False)

        # Show vision status
        if vision_used:
            st.success("✅ AI Vision Model analyzed your image automatically!")
        else:
            st.info("ℹ️ Using manual description (vision model not used)")

        # Display results in tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Analysis", "🎯 Strategy", "✍️ Content", "📄 Raw Data"])
        
        with tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🎨 Visual Aesthetic")
                st.markdown(f"**Colors:** {', '.join(visual_aesthetic.get('colors', []))}")
                st.markdown(f"**Style:** {', '.join(visual_aesthetic.get('style_keywords', []))}")
                st.markdown(f"**Mood:** {visual_aesthetic.get('mood', 'N/A')}")
            
            with col2:
                st.subheader("📝 Topic Semantics")
                st.markdown(f"**Main Theme:** {topic_semantics.get('main_theme', 'N/A')}")
                st.markdown(f"**Subthemes:** {', '.join(topic_semantics.get('subthemes', []))}")
                st.markdown(f"**Brand Tone:** {topic_semantics.get('brand_tone', 'N/A')}")
            
            st.markdown("---")
            
            st.subheader("🌐 Market Intelligence")
            st.write(web_insight.get("summary", "N/A"))
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Key Trends:**")
                for trend in web_insight.get("key_trends", []):
                    st.markdown(f"- {trend}")
            
            with col2:
                st.markdown(f"**Market Sentiment:** {web_insight.get('sentiment', 'N/A')}")
                if web_insight.get("sources"):
                    with st.expander("📚 Sources"):
                        for url in web_insight["sources"]:
                            st.markdown(f"- [{url}]({url})")
        
        with tab2:
            st.subheader("👥 Target Audience Persona")
            aud = strategy["audience"]
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Persona:** {aud.get('name', 'N/A')}")
                st.markdown(f"**Demographics:** {aud.get('demographics', 'N/A')}")
            with col2:
                st.markdown(f"**Psychographics:** {aud.get('psychographics', 'N/A')}")
            
            st.markdown("**Key Needs:**")
            for need in aud.get("needs", []):
                st.markdown(f"- {need}")
            
            st.markdown("**Best Channels:**")
            for channel in aud.get("channels", []):
                st.markdown(f"- {channel}")
        
        with tab3:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🐦 Social Media Posts")
                for i, tweet in enumerate(strategy.get("tweets", []), 1):
                    with st.container():
                        st.markdown(f"**Tweet {i}:**")
                        st.info(tweet)
                        if st.button(f"📋 Copy Tweet {i}", key=f"copy_tweet_{i}"):
                            st.code(tweet, language=None)
            
            with col2:
                st.subheader("📝 Blog Concept")
                st.markdown(f"**Title:** {strategy.get('blog_title', 'N/A')}")
                st.markdown("**Outline:**")
                for section in strategy.get("blog_outline", []):
                    st.markdown(f"- {section}")
                
                with st.expander("📄 Full Summary"):
                    st.write(strategy.get("blog_summary", "N/A"))
            
            st.markdown("---")
            
            st.subheader("🎬 Video Script")
            st.markdown(f"**Title:** {strategy.get('video_script_title', 'N/A')}")
            st.markdown("**Scenes:**")
            for i, scene in enumerate(strategy.get("video_script_scenes", []), 1):
                st.markdown(f"{i}. {scene}")
        
        with tab4:
            st.json(result)
            
            # Download option
            json_str = json.dumps(result, indent=2)
            st.download_button(
                label="⬇️ Download Full Results (JSON)",
                data=json_str,
                file_name="ad_genie_output.json",
                mime="application/json"
            )

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🧞‍♂️ <strong>Ad Genie</strong> - Powered by Free AI Models</p>
        <p style='font-size: 0.8em; color: gray;'>
            KMIT CSE Major Project 2025-26 | Team: K Saanvi, M Divya Bharathi, Arekanti Mercy, Chavan Supriya, Nenavath Sreelatha
        </p>
    </div>
    """,
    unsafe_allow_html=True
)