import os
import json
import time
import streamlit as st
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

# =========  ENVIRONMENT CHECK  =========
HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    st.error("⚠️ HF_TOKEN environment variable is not set. Please set it to use the AI models.")
    st.stop()

# Import core agent (must happen AFTER token check)
try:
    from core_agent import run_pipeline
except ImportError:
    # If running from src/ directly or via streamlit run src/app.py
    from .core_agent import run_pipeline

# =========  PAGE CONFIG  =========
st.set_page_config(
    page_title="Ad Genie - Multi-Modal Marketing AI",
    page_icon="🧞‍♂️",
    layout="wide"
)

# =========  STYLING  =========
st.markdown("""
    <style>
    /* Dark Theme Global Overrides */
    .main {
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    /* Elegant Header */
    h1 {
        color: #ffffff !important;
        font-weight: 800 !important;
        padding-bottom: 1rem;
    }
    
    /* Force all text to be light */
    p, span, label, .stMarkdown, div[data-testid="stExpander"] p {
        color: #e2e8f0 !important;
    }

    h2, h3 {
        color: #cbd5e1 !important;
    }
    
    /* Input Area - Deep Charcoal with Light Text */
    .stTextArea textarea, .stTextInput input {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }

    /* Form Container - Midnight Navy */
    [data-testid="stForm"] {
        border: 1px solid #334155;
        border-radius: 12px;
        background-color: #1e293b;
        padding: 2.5rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.4);
    }
    
    /* Button - Vibrant Indigo Gradient */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: 700;
        background: linear-gradient(90deg, #4f46e5 0%, #06b6d4 100%);
        color: #ffffff !important;
        border: none;
        padding: 0.7rem;
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton>button:hover {
        background: linear-gradient(90deg, #6366f1 0%, #22d3ee 100%);
        box-shadow: 0 0 20px rgba(79, 70, 229, 0.4);
        transform: translateY(-1px);
    }

    /* Sidebar Refinement */
    [data-testid="stSidebar"] {
        background-color: #020617 !important;
    }

    /* Tabs - Clean Dark Look */
    .stTabs [data-baseweb="tab-list"] {
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8 !important;
    }
    .stTabs [aria-selected="true"] {
        color: #6366f1 !important;
    }

    /* Expander/Cards */
    div[data-testid="stExpander"] {
        background-color: #0f172a !important;
        border: 1px solid #334155 !important;
    }

    /* Magic Word Styling */
    .magic-word {
        font-family: 'Comic Sans MS', 'Chalkboard SE', 'Comic Neue', sans-serif;
        background: linear-gradient(90deg, #f43f5e 0%, #d946ef 50%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 900;
        text-shadow: 0px 0px 15px rgba(217, 70, 239, 0.5);
        font-style: italic;
    }
    </style>
    """, unsafe_allow_html=True)

# =========  HEADER  =========
st.markdown("""
<div style='text-align: center;'>
    <h1>🧞‍♂️ Ad Genie</h1>
    <h3>Where Marketing Meets <span class='magic-word'>Magic ✨</span></h3>
    <p style='margin-top: 1rem;'>
        Ad Genie is a multi-modal AI agent designed to automate the generation of marketing campaigns.<br>
        Simply upload a product image and describe your campaign goals, and the genie will do the rest!
    </p>
</div>
""", unsafe_allow_html=True)

# =========  SIDEBAR SETTINGS  =========
with st.sidebar:
    st.header("⚙️ Settings & Models")
    
    use_vision = st.checkbox(
        "Use AI Vision Model", 
        value=True,
        help="Enable to let AI analyze your image automatically. Disable to provide a manual description."
    )
    
    if use_vision:
        vision_model = st.selectbox(
            "Vision Model",
            [
                "Salesforce/blip-image-captioning-large",
                "llava-hf/llava-1.5-7b-hf",
                "Salesforce/blip-image-captioning-base",
                "nlpconnect/vit-gpt2-image-captioning",
            ],
            help="BLIP-large is balanced, LLaVA is more accurate but may take longer to load."
        )
        st.info(f"📊 Active Vision AI: **{vision_model.split('/')[-1]}**")
    
    st.markdown("---")
    st.markdown("**🤖 Powered By:**")
    st.markdown("- 🧠 **LLaMA-3-8B** (Text Strategy)")
    st.markdown("- 👁️ **BLIP/LLaVA** (Image Analysis)")
    st.markdown("- 🔍 **DuckDuckGo** (Market Trends)")
    
    st.markdown("---")
    st.markdown("**📚 Project Info**")
    st.markdown("""
    **Final Year Major Project**  
    *KMIT CSE 2025-26*
    
    **Team Members:**
    - K Saanvi
    - M Divya Bharathi
    - Arekanti Mercy
    - Chavan Supriya
    - Nenavath Sreelatha
    """)

# =========  MAIN INPUT FORM  =========
with st.form("input_form"):
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📝 Campaign Topic")
        topic = st.text_area(
            "Describe your product or campaign",
            placeholder="Example: Eco-friendly reusable coffee cup for urban professionals who care about sustainability",
            height=180,
            help="Be specific about your product, target audience, and campaign goals for better results."
        )
    
    with col2:
        st.subheader("🖼️ Product Image")
        uploaded_file = st.file_uploader(
            "Upload product image",
            type=["jpg", "jpeg", "png", "webp"],
            help="Clear product photos work best (max 10MB)"
        )
        
        if uploaded_file:
            try:
                # Preview image
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Image Preview", use_container_width=True)
            except Exception as e:
                st.error(f"Error displaying image: {e}")
    
    # Manual description fallback if vision is off or no image
    if not use_vision or not uploaded_file:
        st.subheader("✏️ Manual Image Description")
        st.caption("(Required if no image is uploaded or vision model is disabled)")
        visual_desc = st.text_area(
            "Describe the product visuals manually",
            placeholder="Example: Matte green reusable cup on a wooden desk with a minimalist aesthetic, soft natural lighting.",
            height=100
        )
    else:
        visual_desc = None
    
    st.markdown("<br>", unsafe_allow_html=True)
    submitted = st.form_submit_button(
        "✨ Generate Campaign Magic",
        type="primary",
        use_container_width=True
    )

# =========  PROCESS WHEN SUBMITTED  =========
if submitted:
    # Validations
    if not topic.strip():
        st.error("❌ Please provide a campaign topic!")
        st.stop()
    
    if not uploaded_file and not visual_desc:
        st.error("❌ Please upload an image OR provide a manual visual description!")
        st.stop()
    
    # Prepare image data
    image_bytes = None
    if uploaded_file and use_vision:
        try:
            uploaded_file.seek(0)
            image_bytes = uploaded_file.read()
            if len(image_bytes) == 0:
                st.warning("⚠️ Uploaded image file appears to be empty. Using manual description.")
                image_bytes = None
        except Exception as e:
            st.error(f"❌ Error reading image: {e}")
            image_bytes = None
    
    # Execute Pipeline
    with st.spinner("🔮 Ad Genie is working its magic..."):
        # Status indicators
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            status_text.text("🖼️ Analyzing product visuals...")
            progress_bar.progress(25)
            
            status_text.text("🌐 Researching market intelligence...")
            progress_bar.progress(50)
            
            # Call the agent
            result = run_pipeline(
                topic=topic.strip(),
                visual_description=visual_desc,
                image_bytes=image_bytes,
                vision_model=vision_model if (use_vision and image_bytes) else None
            )
            
            status_text.text("✍️ Crafting content strategy...")
            progress_bar.progress(75)
            
            status_text.text("✅ Magic complete!")
            progress_bar.progress(100)
            
            time.sleep(0.5)
            progress_bar.empty()
            status_text.empty()
            
        except Exception as e:
            st.error(f"❌ Error during processing: {str(e)}")
            st.stop()

    # Extract results
    topic_semantics = result.get("topic_semantics", {})
    visual_aesthetic = result.get("visual_aesthetic", {})
    web_insight = result.get("web_insight", {})
    strategy = result.get("strategy", {})
    vision_used = result.get("vision_used", False)
    
    # Vision feedback
    if vision_used:
        st.success("✅ AI Vision Model successfully analyzed your image!")
        if result.get("vision_description"):
            with st.expander("🔍 See AI Vision Analysis Details"):
                st.write(result["vision_description"])
    elif image_bytes:
        vision_error = result.get("vision_error")
        if vision_error:
            st.warning(f"⚠️ Vision AI fallback: {vision_error}")
            st.info("💡 **Tip:** If the model is loading, wait a minute and try again.")

    # =========  DISPLAY RESULTS  =========
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Market Analysis",
        "🎯 Audience Strategy",
        "✍️ Creative Content",
        "📄 Data View"
    ])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎨 Visual Palette")
            colors = visual_aesthetic.get("colors", [])
            style = visual_aesthetic.get("style_keywords", [])
            mood = visual_aesthetic.get("mood", "N/A")
            
            st.markdown(f"**Dominant Colors:** {', '.join(colors) if colors else 'N/A'}")
            st.markdown(f"**Aesthetic Style:** {', '.join(style) if style else 'N/A'}")
            st.markdown(f"**Mood/Feeling:** {mood}")
        
        with col2:
            st.subheader("📝 Semantic Analysis")
            main_theme = topic_semantics.get("main_theme", "N/A")
            subthemes = topic_semantics.get("subthemes", [])
            brand_tone = topic_semantics.get("brand_tone", "N/A")
            
            st.markdown(f"**Core Theme:** {main_theme}")
            st.markdown(f"**Key Subthemes:** {', '.join(subthemes) if subthemes else 'N/A'}")
            st.markdown(f"**Brand Voice:** {brand_tone}")
        
        st.markdown("---")
        
        st.subheader("🌐 Web Intelligence & Trends")
        summary = web_insight.get("summary", "N/A")
        st.write(summary)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Hot Market Trends:**")
            trends = web_insight.get("key_trends", [])
            if trends:
                for trend in trends:
                    st.markdown(f"- {trend}")
            else:
                st.markdown("- No specific trends detected.")
        
        with col2:
            sentiment = web_insight.get("sentiment", "N/A")
            st.markdown(f"**Overall Market Sentiment:** {sentiment.capitalize()}")
            
            sources = web_insight.get("sources", [])
            if sources:
                with st.expander("📚 View Sources"):
                    for url in sources:
                        st.markdown(f"- [{url}]({url})")
    
    with tab2:
        st.subheader("👥 Target Audience Persona")
        aud = strategy.get("audience", {})
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Persona Profile:** {aud.get('name', 'N/A')}")
            st.markdown(f"**Demographics:** {aud.get('demographics', 'N/A')}")
        with col2:
            st.markdown(f"**Psychographics:** {aud.get('psychographics', 'N/A')}")
        
        st.markdown("**User Needs & Pain Points:**")
        needs = aud.get("needs", [])
        if needs:
            for need in needs:
                st.markdown(f"- {need}")
        
        st.markdown("**Recommended Channels:**")
        channels = aud.get("channels", [])
        if channels:
            st.info(", ".join(channels))
    
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🐦 Social Media Posts")
            tweets = strategy.get("tweets", [])
            if tweets:
                for i, tweet in enumerate(tweets, 1):
                    st.markdown(f"**Draft {i}:**")
                    st.info(tweet)
                    if st.button(f"📋 Copy Post {i}", key=f"copy_tweet_{i}"):
                        st.code(tweet, language=None)
            else:
                st.warning("No social media content generated.")
        
        with col2:
            st.subheader("📝 Blog Concept")
            blog_title = strategy.get("blog_title", "N/A")
            st.markdown(f"**Title:** {blog_title}")
            
            st.markdown("**Key Outline:**")
            outline = strategy.get("blog_outline", [])
            if outline:
                for section in outline:
                    st.markdown(f"- {section}")
            
            blog_summary = strategy.get("blog_summary", "N/A")
            with st.expander("📄 View Full Concept Summary"):
                st.write(blog_summary)
        
        st.markdown("---")
        st.subheader("🎬 Promotional Video Script")
        video_title = strategy.get("video_script_title", "N/A")
        st.markdown(f"**Video Title:** {video_title}")
        
        scenes = strategy.get("video_script_scenes", [])
        if scenes:
            for i, scene in enumerate(scenes, 1):
                st.markdown(f"**Scene {i}:** {scene}")
    
    with tab4:
        st.subheader("📦 Complete Pipeline Output (JSON)")
        st.json(result)
        
        json_str = json.dumps(result, indent=2)
        st.download_button(
            label="⬇️ Download Strategy JSON",
            data=json_str,
            file_name="ad_genie_output.json",
            mime="application/json"
        )

# =========  FOOTER  =========
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🧞‍♂️ <strong>Ad Genie</strong> - Powered by Multi-Modal Generative AI</p>
        <p style='font-size: 0.8em; color: gray;'>
            © 2025-26 KMIT Major Project | Intelligent Campaign Creation
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
