---
title: Ad Genie
emoji: 🧞
colorFrom: purple
colorTo: pink
sdk: streamlit
sdk_version: 1.41.0
app_file: src/streamlit_app.py
pinned: false
---

# 🧞‍♂️ Ad Genie: Where Marketing Meets Magic

Ad Genie is a Multi-Modal AI Agent designed for intelligent marketing campaign creation. It integrates language, vision, and real-time web intelligence to produce context-aware, high-quality, and audience-specific marketing content automatically.

## ✨ Features

- **🖼️ AI Vision Analysis:** Automatically analyzes product images to extract colors, style, and mood.
- **🌐 Web Intelligence:** Performs real-time web searches using DuckDuckGo to gather latest market trends and news.
- **🧠 Multi-Modal Reasoning:** Combines visual and textual understanding using models like LLaMA-3 and BLIP/LLaVA.
- **✍️ Content Generation:** Generates a complete content strategy including:
    - Target Audience Persona
    - Social Media Posts (Tweets)
    - Blog Post Concepts & Summaries
    - Promotional Video Scripts

## 🚀 Tech Stack

- **UI Framework:** [Streamlit](https://streamlit.io/)
- **Vision Models:** BLIP, LLaVA (via Hugging Face)
- **Language Models:** Meta LLaMA-3-8B (via Hugging Face)
- **Search Engine:** DuckDuckGo News
- **Data Processing:** Pillow, Requests

## 🛠️ How to Use

1. **Set up Environment:** Ensure you have an `HF_TOKEN` environment variable set with a valid Hugging Face API token.
2. **Input Campaign Topic:** Describe your product or campaign goals in the text area.
3. **Upload Image:** Provide a clear product photo for AI analysis (or provide a manual description).
4. **Generate:** Click "Generate Campaign Magic" and wait for the Genie to process.
5. **Explore & Download:** Review the analysis, strategy, and content across different tabs and download the results as JSON.

## 👥 Team (KMIT CSE 2025-26)

- K Saanvi
- M Divya Bharathi
- Arekanti Mercy
- Chavan Supriya
- Nenavath Sreelatha