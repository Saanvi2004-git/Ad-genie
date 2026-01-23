import os
import json
import streamlit as st
from PIL import Image

# =========  ENVIRONMENT CHECK  =========
HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    st.error("⚠️ HF_TOKEN environment variable is not set.")
    st.info("""
    **To fix this:**
    1. Go to Space Settings
    2. Click 'Variables and secrets'
    3. Add new secret: HF_TOKEN = your_huggingface_token
    4. Restart the Space
    """)
    st.stop()

# Import core agent (must happen AFTER token check)
from core_agent import run_pipeline

# =========  PAGE CONFIG  =========
st.set_page_config(
    page_title="Ad Genie - Multi-Modal Marketing AI",
    page_icon="🧞‍♂️",
    layout="wide"
)

# =========  HEADER  =========
st.title("🧞‍♂️ Ad Genie: Where Marketing Meets Magic")
st.markdown("""
Upload a product image and describe your campaign. Ad Genie will:
- 🖼️ **Analyze** your product image automatically using AI vision
- 🌐 **Research** market trends and competitor insights
- ✍️ **Generate** tweets, blog concepts, and video scripts
""")

# =========  SIDEBAR SETTINGS  =========
with st.sidebar:
    st.header("⚙️ Settings")
    
    use_vision = st.checkbox(
        "Use AI Vision Model", 
        value=True,
        help="Uncheck to manually describe image instead"
    )
    
    if use_vision:
        vision_model = st.selectbox(
            "Vision Model",
            [
                "Salesforce/blip-image-captioning-large",  # ⭐ Recommended
                "Salesforce/blip-image-captioning-base",   # Faster
                "nlpconnect/vit-gpt2-image-captioning",   # Alternative
            ],
            help="BLIP-large is most accurate, base is fastest"
        )
        st.info(f"📊 Using: **{vision_model.split('/')[-1]}**")
    
    st.markdown("---")
    st.markdown("**🤖 AI Models:**")
    st.markdown("- 🧠 LLaMA-3-8B (text)")
    st.markdown("- 👁️ BLIP-2/LLaVA (vision)")
    st.markdown("- 🔍 DuckDuckGo (search)")
    
    st.markdown("---")
    st.markdown("**📚 About**")
    st.markdown("""
    Final Year Project  
    **KMIT CSE 2025-26**
    
    Team:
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
            "Describe your product/campaign",
            placeholder="Example: Eco-friendly reusable coffee cup for urban professionals who care about sustainability and want to reduce plastic waste",
            height=150,
            help="Be specific about your product, target audience, and campaign goals"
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
            try:
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Image", use_container_width=True)
            except Exception as e:
                st.error(f"Error loading image: {e}")
    
    # Fallback manual description (only if vision disabled or no image)
    if not use_vision or not uploaded_file:
        st.subheader("✏️ Manual Image Description")
        st.caption("(Required if no image uploaded or vision disabled)")
        visual_desc = st.text_area(
            "Describe the product image",
            placeholder="Example: Matte green reusable cup on wooden desk with laptop, minimalist style, soft natural lighting",
            height=100
        )
    else:
        visual_desc = None
    
    # Submit button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        submitted = st.form_submit_button(
            "✨ Generate Campaign",
            type="primary",
            use_container_width=True
        )

# =========  PROCESS WHEN SUBMITTED  =========
if submitted:
    # Validation
    if not topic.strip():
        st.error("❌ Campaign topic is required!")
        st.stop()
    
    if not uploaded_file and not visual_desc:
        st.error("❌ Please upload an image OR provide a manual description!")
        st.stop()
    
    # ========== FIX: PROPER IMAGE BYTES EXTRACTION ==========
    image_bytes = None
    if uploaded_file and use_vision:
        try:
            # CRITICAL FIX: Reset file pointer to beginning
            uploaded_file.seek(0)
            # Read the bytes
            image_bytes = uploaded_file.read()
            
            # DEBUG: Show bytes info
            st.info(f"🔍 Debug: Image loaded, size: {len(image_bytes)} bytes")
            
            # Validate it's actually image data
            if len(image_bytes) == 0:
                st.warning("⚠️ Image file is empty, using manual description")
                image_bytes = None
            elif len(image_bytes) > 10 * 1024 * 1024:  # 10MB limit
                st.warning("⚠️ Image too large (>10MB), using manual description")
                image_bytes = None
                
        except Exception as e:
            st.error(f"❌ Error reading image: {e}")
            st.exception(e)
            image_bytes = None
            st.warning("Using manual description fallback")
    
    # Progress indicators
    with st.spinner("🔮 Ad Genie is working its magic..."):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Step 1: Vision analysis
            if image_bytes:
                status_text.text("🖼️ Analyzing product image with AI vision...")
            else:
                status_text.text("📝 Using manual description...")
            progress_bar.progress(25)
            
            # Step 2: Run pipeline
            status_text.text("🧠 Processing topic and context...")
            progress_bar.progress(50)
            
            # CRITICAL: Pass image_bytes AND selected vision model
            result = run_pipeline(
                topic=topic.strip(),
                visual_description=visual_desc if not image_bytes else None,
                image_bytes=image_bytes,
                vision_model=vision_model if use_vision else None
            )
            
            # Step 3: Web intelligence
            status_text.text("🌐 Researching market trends...")
            progress_bar.progress(75)
            
            # Step 4: Complete
            status_text.text("✅ Generating content strategy...")
            progress_bar.progress(100)
            
            # Clear progress
            import time
            time.sleep(0.5)
            progress_bar.empty()
            status_text.empty()
            
        except Exception as e:
            st.error(f"❌ Error during processing: {str(e)}")
            st.exception(e)
            st.stop()
    
    # Extract results
    topic_semantics = result.get("topic_semantics", {})
    visual_aesthetic = result.get("visual_aesthetic", {})
    web_insight = result.get("web_insight", {})
    strategy = result.get("strategy", {})
    vision_used = result.get("vision_used", False)
    
    # Success message with detailed feedback
    if vision_used:
        st.success("✅ AI Vision Model analyzed your image automatically!")
        # Show what vision saw (debug info)
        if result.get("vision_description"):
            with st.expander("🔍 What Vision AI Saw"):
                st.write(result["vision_description"])
    else:
        st.info("ℹ️ Using manual description (vision model not used)")
        if image_bytes:
            vision_error = result.get("vision_error")
            if vision_error:
                st.error(f"⚠️ Vision Error: {vision_error}")
                
                # Provide helpful suggestions
                if "loading" in vision_error.lower():
                    st.info("💡 **Tip:** The model is warming up. Try again in 30-60 seconds.")
                elif "timeout" in vision_error.lower():
                    st.info("💡 **Tip:** The model is busy. Try uploading a smaller image or try again later.")
                elif "API" in vision_error:
                    st.info("💡 **Tip:** Check that your HF_TOKEN has proper permissions at https://huggingface.co/settings/tokens")
            else:
                st.warning("⚠️ Vision analysis failed - check HF Space logs for details")
    
    # =========  DISPLAY RESULTS IN TABS  =========
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Analysis",
        "🎯 Strategy",
        "✍️ Content",
        "📄 Raw Data"
    ])
    
    # --- TAB 1: ANALYSIS ---
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎨 Visual Aesthetic")
            colors = visual_aesthetic.get("colors", [])
            style = visual_aesthetic.get("style_keywords", [])
            mood = visual_aesthetic.get("mood", "N/A")
            
            st.markdown(f"**Colors:** {', '.join(colors) if colors else 'N/A'}")
            st.markdown(f"**Style:** {', '.join(style) if style else 'N/A'}")
            st.markdown(f"**Mood:** {mood}")
        
        with col2:
            st.subheader("📝 Topic Semantics")
            main_theme = topic_semantics.get("main_theme", "N/A")
            subthemes = topic_semantics.get("subthemes", [])
            brand_tone = topic_semantics.get("brand_tone", "N/A")
            
            st.markdown(f"**Main Theme:** {main_theme}")
            st.markdown(f"**Subthemes:** {', '.join(subthemes) if subthemes else 'N/A'}")
            st.markdown(f"**Brand Tone:** {brand_tone}")
        
        st.markdown("---")
        
        st.subheader("🌐 Market Intelligence")
        summary = web_insight.get("summary", "N/A")
        st.write(summary)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Key Trends:**")
            trends = web_insight.get("key_trends", [])
            if trends:
                for trend in trends:
                    st.markdown(f"- {trend}")
            else:
                st.markdown("- No trends identified")
        
        with col2:
            sentiment = web_insight.get("sentiment", "N/A")
            st.markdown(f"**Market Sentiment:** {sentiment}")
            
            sources = web_insight.get("sources", [])
            if sources:
                with st.expander("📚 Sources"):
                    for url in sources:
                        st.markdown(f"- [{url}]({url})")
    
    # --- TAB 2: STRATEGY ---
    with tab2:
        st.subheader("👥 Target Audience Persona")
        
        aud = strategy.get("audience", {})
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Persona:** {aud.get('name', 'N/A')}")
            st.markdown(f"**Demographics:** {aud.get('demographics', 'N/A')}")
        
        with col2:
            st.markdown(f"**Psychographics:** {aud.get('psychographics', 'N/A')}")
        
        st.markdown("**Key Needs:**")
        needs = aud.get("needs", [])
        if needs:
            for need in needs:
                st.markdown(f"- {need}")
        else:
            st.markdown("- No specific needs identified")
        
        st.markdown("**Best Channels:**")
        channels = aud.get("channels", [])
        if channels:
            for channel in channels:
                st.markdown(f"- {channel}")
        else:
            st.markdown("- No channels specified")
    
    # --- TAB 3: CONTENT ---
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🐦 Social Media Posts")
            tweets = strategy.get("tweets", [])
            
            if tweets:
                for i, tweet in enumerate(tweets, 1):
                    with st.container():
                        st.markdown(f"**Post {i}:**")
                        st.info(tweet)
                        
                        # Copy button (shows code block when clicked)
                        if st.button(f"📋 Copy Post {i}", key=f"copy_tweet_{i}"):
                            st.code(tweet, language=None)
            else:
                st.warning("No social media posts generated")
        
        with col2:
            st.subheader("📝 Blog Concept")
            
            blog_title = strategy.get("blog_title", "N/A")
            st.markdown(f"**Title:** {blog_title}")
            
            st.markdown("**Outline:**")
            outline = strategy.get("blog_outline", [])
            if outline:
                for section in outline:
                    st.markdown(f"- {section}")
            else:
                st.markdown("- No outline available")
            
            blog_summary = strategy.get("blog_summary", "N/A")
            with st.expander("📄 Full Summary"):
                st.write(blog_summary)
        
        st.markdown("---")
        
        st.subheader("🎬 Video Advertisement Script")
        
        video_title = strategy.get("video_script_title", "N/A")
        st.markdown(f"**Title:** {video_title}")
        
        st.markdown("**Scenes:**")
        scenes = strategy.get("video_script_scenes", [])
        if scenes:
            for i, scene in enumerate(scenes, 1):
                st.markdown(f"{i}. {scene}")
        else:
            st.markdown("- No video script generated")
    
    # --- TAB 4: RAW DATA ---
    with tab4:
        st.subheader("📦 Complete JSON Output")
        st.json(result)
        
        # Download button
        json_str = json.dumps(result, indent=2)
        st.download_button(
            label="⬇️ Download Full Results (JSON)",
            data=json_str,
            file_name="ad_genie_campaign_output.json",
            mime="application/json"
        )

# =========  FOOTER  =========
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🧞‍♂️ <strong>Ad Genie</strong> - Powered by Free AI Models</p>
        <p style='font-size: 0.8em; color: gray;'>
            KMIT CSE Major Project 2025-26
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# Add to sidebar for testing
st.markdown("---")
if st.button("🧪 Test Local Vision"):
    if uploaded_file:
        uploaded_file.seek(0)
        test_bytes = uploaded_file.read()
        
        from core_agent import analyze_image_locally
        result = analyze_image_locally(test_bytes)
        
        if result["success"]:
            st.success("✅ Local vision working!")
            st.write(result["description"])
        else:
            st.error(f"❌ Error: {result['error']}")
    else:
        st.warning("Upload an image first")
```

---

## 📊 **EXPECTED BEHAVIOR NOW**

### **Scenario 1: HF API Works**
```
[VISION] Attempt 1/2...
[VISION] Raw result: a white earbud on black surface
[VISION] ✓ Success: Product image showing: a white earbud...
✅ AI Vision Model analyzed your image automatically!
```

### **Scenario 2: HF API Fails → Local Fallback**
```
[VISION] Attempt 1/2...
[VISION] Exception: API error
[VISION] Attempt 2/2...
[VISION] Exception: API error
[VISION] All API attempts failed, trying local analysis...
[LOCAL VISION] Generated description: Product image with white, black...
✅ AI Vision Model analyzed your image automatically!
```

### **Scenario 3: Everything Fails → Manual**
```
⚠️ Vision Error: All vision methods failed
ℹ️ Using manual description (vision model not used)