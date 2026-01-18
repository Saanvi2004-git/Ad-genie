---
title: Ad Genie - Multi-Modal Marketing AI
emoji: 🧞‍♂️
colorFrom: purple
colorTo: pink
sdk: streamlit
sdk_version: 1.53.0
app_file: streamlit.py
pinned: false
---

# 🧞‍♂️ Ad Genie: Where Marketing Meets Magic

AI-powered marketing campaign generator using multi-modal intelligence.

## ✨ Features

- 🖼️ **Automatic Image Analysis** - Upload product photos, AI extracts visual features
- 🌐 **Real-Time Market Research** - Latest trends, competitor insights, news
- ✍️ **Content Generation** - Social media posts, blog outlines, video scripts
- 🎯 **Audience Personas** - Data-driven customer profiling
- 📊 **Market Intelligence** - Sentiment analysis, trend detection

## 🚀 How to Use

1. **Upload** a product image (JPG, PNG, WEBP)
2. **Describe** your campaign topic and goals
3. **Click** "Generate Campaign"
4. **Get** complete marketing strategy in seconds!

## 📝 Example

**Input:**
- 📸 Image: Eco-friendly reusable coffee cup
- 📝 Topic: "Sustainable product for urban millennials who care about the environment"

**Output:**
- 3 ready-to-post social media tweets
- Blog article concept with outline
- 30-second video advertisement script
- Target audience persona analysis
- Current market trends and sentiment

## 🛠️ Technology Stack

### AI Models (All Free Tier)
- **Vision Model:** Salesforce BLIP-2 / Meta LLaVA-1.5
- **Language Model:** Meta LLaMA-3-8B-Instruct
- **Web Intelligence:** DuckDuckGo Search API

### Framework
- **UI:** Streamlit
- **ML Infrastructure:** HuggingFace Inference API
- **Image Processing:** Pillow (PIL)

## 🎓 Academic Project

**Institution:** Keshav Memorial Institute of Technology (KMIT)  
**Department:** Computer Science and Engineering  
**Academic Year:** 2025-26  
**Project Type:** Final Year Major Project (Stage-I)

**Team Members:**
1. K Saanvi (22BD1A05CQ)
2. M Divya Bharathi (22BD1A05D2)
3. Arekanti Mercy (23BD5A0540)
4. Chavan Supriya (23BD5A0541)
5. Nenavath Sreelatha (23BD5A0544)

**Faculty Supervisor:** Ms. A Gouthami, Assistant Professor, CSE

## 🔬 Technical Approach

### Multi-Modal Pipeline

```
User Input (Image + Text)
         ↓
Vision Analysis (BLIP-2/LLaVA)
         ↓
Topic Semantics Extraction (LLaMA-3)
         ↓
Web Intelligence (DuckDuckGo)
         ↓
Content Strategy Generation
         ↓
Output (Tweets, Blog, Video, Persona)
```

### Key Innovations

1. **Multi-Modal Reasoning:** Combines visual aesthetics with textual semantics
2. **Real-Time Context:** Fetches latest market trends before content generation
3. **Marketing-Focused:** Optimized prompts for actionable business content
4. **Free & Open:** 100% free models and APIs, no paid subscriptions

## 📊 Use Cases

### E-Commerce Sellers
- Product launch campaigns
- Social media content calendars
- Competitor positioning

### Marketing Agencies
- Client campaign ideation
- Content strategy prototyping
- Audience research

### Startups & SMBs
- Low-cost marketing automation
- Brand voice development
- Go-to-market planning

### Content Creators
- Sponsored content scripts
- Product review outlines
- Influencer collaboration briefs

## 🔒 Privacy & Data

- **No Data Storage:** Images and inputs are processed in memory only
- **No User Tracking:** We don't collect or store personal information
- **Temporary Processing:** All data is deleted after session ends
- **Open Source Models:** Using transparent, publicly available AI

## 🚧 Current Limitations

- Free API rate limits (1000 requests/day per HuggingFace account)
- Processing time: 10-20 seconds per campaign
- Vision model works best with clear, well-lit product photos
- English language only (Hindi/multilingual in future sprints)
- News trends limited to publicly available web sources

## 🛣️ Roadmap

### ✅ Sprint 1 (Completed)
- Text-based topic analysis
- Web search integration
- Basic content generation

### 🔄 Sprint 2 (In Progress)
- Automated image analysis
- Vision-language model integration
- Enhanced UI with file upload

### 📅 Sprint 3 (Planned)
- Multi-source data retrieval (Amazon, Flipkart reviews)
- Advanced sentiment analysis
- Competitor intelligence

### 📅 Sprint 4-7 (Future)
- Platform-specific content (Instagram, TikTok, LinkedIn)
- SEO optimization
- Indian market specialization
- Image generation (ads, graphics)
- Multilingual support

## 🤝 Contributing

This is an academic project, but we welcome feedback and suggestions!

**Found a bug?** Open an issue in the community tab.  
**Have an idea?** Share it in discussions.  
**Want to collaborate?** Contact us through KMIT CSE department.

## 📚 References

1. Li et al. (2023). "BLIP-2: Bootstrapping Language-Image Pre-training"
2. Liu et al. (2023). "Visual Instruction Tuning (LLaVA)"
3. Touvron et al. (2023). "LLaMA: Open and Efficient Foundation Language Models"
4. DuckDuckGo Search API Documentation

## 📜 License

Academic project for educational purposes.  
AI models used are subject to their respective licenses (Apache 2.0, MIT, etc.)

## 🙏 Acknowledgments

- **HuggingFace** for free inference API and model hosting
- **Meta AI** for LLaMA-3 and open-source AI research
- **Salesforce Research** for BLIP-2 vision model
- **KMIT Faculty** for guidance and support
- **Open-source community** for tools and libraries

---

<div align="center">

**Built with ❤️ by KMIT CSE Students**

*Transforming marketing through AI, one campaign at a time* 🚀

[🌐 Try It Now](https://huggingface.co/spaces/YOUR_USERNAME/ad-genie) | [📖 Documentation](https://github.com/YOUR_REPO) | [🎓 About KMIT](https://kmit.in)

</div>