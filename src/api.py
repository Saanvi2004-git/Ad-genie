import os
import io
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn

# Load environment variables
load_dotenv()

# Import the core agent logic
from core_agent import run_pipeline

app = FastAPI(title="Ad Genie API")

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Ad Genie API is running"}

@app.post("/generate")
async def generate_campaign(
    topic: str = Form(...),
    visual_description: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Endpoint to trigger the multi-modal marketing pipeline.
    """
    try:
        image_bytes = None
        if image:
            image_bytes = await image.read()
            
        # Use the existing pipeline
        result = run_pipeline(
            topic=topic,
            visual_description=visual_description,
            image_bytes=image_bytes
        )
        
        return result
    except Exception as e:
        print(f"Error in /generate: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # Start the server
    uvicorn.run(app, host="0.0.0.0", port=8005)
