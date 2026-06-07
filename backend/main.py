from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
import json
from dotenv import load_dotenv
from groq import Groq
import os
import numpy as np
from PIL import Image
import io
import os

try:
    import tensorflow as tf
    HAS_TENSORFLOW = True
except ImportError:
    HAS_TENSORFLOW = False
    print("Warning: Tensorflow is not installed or corrupted. Deepfake image model will not load.")

app = FastAPI(title="AI Authenticity Checker API")

# --- MODEL PATHS ---
# We assume current working directory is /backend so we traverse up
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# FAKE_NEWS_MODEL_PATH removed (using Gemini API instead)
DEEPFAKE_MODEL_PATH = os.path.join(BASE_DIR, "Model_2_deep_fake_image", "fixed_model.keras")

# --- GLOBAL MODEL VARS ---
image_model = None
device = None

@app.on_event("startup")
async def load_models():
    global image_model, device
    
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")
    if api_key and api_key != "your_groq_api_key_here":
        print("Groq API successfully connected!")
    else:
        print("Warning: GROQ_API_KEY is missing from .env file!")

    print("Loading Deepfake Image Model...")
    try:
        if HAS_TENSORFLOW:
            # Load the Keras .h5 model
            image_model = tf.keras.models.load_model(DEEPFAKE_MODEL_PATH)
            print("Deepfake Image Model loaded successfully.")
        else:
            print("Tensorflow not available, skipping Deepfake Image Model load.")
    except Exception as e:
        print(f"Error loading Deepfake Model: {e}")

# --- API ENDPOINTS ---

class NewsInput(BaseModel):
    text: str

@app.post("/api/detect/fake-news")
async def detect_fake_news(data: NewsInput):
    text = data.text
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
        
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is missing. Please add it to your backend/.env file.")
        
    try:
        client = Groq(api_key=api_key)
        
        prompt = f"""You are a strict, highly accurate fact-checking AI. 
Evaluate the following news snippet and determine if it is "Fake News" or "Real News".
Output exactly and ONLY a JSON object with two keys:
"label": A string strictly either "Fake News" or "Real News".
"confidence": A float between 0.0 and 1.0 representing your confidence in your assessment.

News Snippet: "{text}"
"""
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a JSON-only API. You must strictly output valid JSON and nothing else."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        
        # Extract and parse JSON
        result_text = chat_completion.choices[0].message.content.strip()
        data_json = json.loads(result_text)
        
        return {
            "label": data_json.get("label", "Unknown"),
            "confidence": float(data_json.get("confidence", 0.5))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Groq API Error: {str(e)}")

@app.post("/api/detect/deepfake")
async def detect_deepfake(file: UploadFile = File(...)):
    if not image_model:
        raise HTTPException(status_code=500, detail="Image model is not loaded.")
        
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file is not an image.")
        
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        
        # Model was trained on 128x128 images
        target_size = (128, 128) 
        image = image.resize(target_size)
        
        img_array = np.array(image)
        # EfficientNetB0 in Keras automatically expects inputs in [0, 255] and has an internal Rescaling layer!
        img_array = np.expand_dims(img_array, axis=0) # adding batch dimension
        
        # Run prediction
        predictions = image_model.predict(img_array)
        
        # Assuming binary classification where 0=Real and 1=Fake, or sigmoid output.
        # It could also be categorical. Let's handle 1D sigmoid probability first.
        if isinstance(predictions, np.ndarray):
            pred_val = predictions[0]
            if len(pred_val) == 1 or predictions.shape[-1] == 1:
                prob = float(pred_val[0])
                # In most generator setups: 0 = Deepfake/Fake, 1 = Real (Alphabetical)
                label = "Deepfake" if prob < 0.5 else "Real Image"
                confidence = prob if prob >= 0.5 else 1.0 - prob
            elif len(pred_val) == 2: # [prob_real, prob_fake] or vice versa
                label_id = np.argmax(pred_val)
                prob = float(pred_val[label_id])
                # Assuming 0 is deepfake, 1 is real
                label = "Deepfake" if label_id == 0 else "Real Image"
                confidence = prob
            else:
                prob = float(pred_val[0])
                label = "Unknown"
                confidence = prob
        else:
            raise Exception("Unexpected output shape from model.")
            
        return {
            "label": label,
            "confidence": confidence
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- STATIC FILES (FRONTEND) ---
frontend_path = os.path.join(BASE_DIR, "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import os
    import sys
    
    # Determine the correct import string based on the current working directory.
    # Uvicorn's reload=True spawns a new process in the original current working directory.
    current_dir = os.getcwd()
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    
    if current_dir == backend_dir:
        # We are already inside the backend folder
        app_string = "main:app"
    else:
        # We are likely in the root folder, so the module is 'backend.main'
        app_string = "backend.main:app"
        
    uvicorn.run(app_string, host="0.0.0.0", port=8000, reload=True)
