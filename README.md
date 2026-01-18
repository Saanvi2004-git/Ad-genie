---
pinned: false
---
ad-genie/
│
├── README.md                  # Configuration + documentation (use artifact above)
├── requirements.txt           # Python dependencies
├── streamlit.py              # Main app file (your UI code)
├── core_agent.py             # Pipeline logic (your backend)
├── .gitignore                # Optional: ignore cache files
└── packages.txt              # Optional: system dependencies (if needed)


### FILE 1: README.md
---
Use the artifact I just created above
Copy it exactly as shown, including the YAML frontmatter (the --- section at top)


### FILE 2: requirements.txt
---
streamlit==1.28.0
huggingface_hub==0.19.4
duckduckgo-search==3.9.6
Pillow==10.1.0
requests==2.31.0


### FILE 3: streamlit.py
---
Your current streamlit app code (with image upload)
Make sure it imports from core_agent correctly


### FILE 4: core_agent.py
---
Your current pipeline code with vision integration


### FILE 5: .gitignore (optional but recommended)
---
__pycache__/
*.pyc
*.pyo
.DS_Store
.env
*.log
.streamlit/


### FILE 6: packages.txt (only if you get system errors)
---
# Usually not needed, but if you get errors about missing system libraries:
# libgl1-mesa-glx
# libglib2.0-0