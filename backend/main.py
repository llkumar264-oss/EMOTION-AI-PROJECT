from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import shutil
import os
import logging

# --- NEW: Import ALL our models ---
from models.text_model import predict_text_emotion
from models.voice_model import predict_voice_emotion
from models.face_model import predict_face_emotion  # <-- NEW
from models.fusion import get_fused_emotion      # <-- NEW

# --- Setup ---
app = FastAPI(title="EmotionAI API - ADVANCED")
logging.basicConfig(level=logging.INFO)

# Allow all origins for simplicity during hackathon
origins = ["*"] 

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- API Endpoints ---
@app.get("/")
def read_root():
    return {"message": "Welcome to the ADVANCED EmotionAI Hackathon API"}

@app.post("/predict/advanced_multimodal")
async def predict_advanced_multimodal(
    text_input: str = Form(...),
    audio_file: UploadFile = File(...),
    image_file: UploadFile = File(...)  # <-- NEW
):
    """
    This is the ADVANCED endpoint.
    It takes text, audio, AND an image, runs all 3 models,
    and fuses the results.
    """

    # Create temporary paths for our files
    temp_audio_path = f"temp_{audio_file.filename}"
    temp_image_path = f"temp_{image_file.filename}"

    try:
        # Save the audio file
        with open(temp_audio_path, "wb") as buffer:
            shutil.copyfileobj(audio_file.file, buffer)
        logging.info(f"Saved temporary audio file to {temp_audio_path}")

        # Save the image file
        with open(temp_image_path, "wb") as buffer:
            shutil.copyfileobj(image_file.file, buffer)
        logging.info(f"Saved temporary image file to {temp_image_path}")

        # --- Run all 3 models in parallel ---

        # 1. Get Text Emotion
        text_result = predict_text_emotion(text_input)
        if "error" in text_result:
            logging.warning(f"Text model error: {text_result['error']}")
            # Don't stop, just log it

        # 2. Get Voice Emotion
        voice_result = predict_voice_emotion(temp_audio_path)
        if "error" in voice_result:
            logging.warning(f"Voice model error: {voice_result['error']}")

        # 3. Get Face Emotion
        face_result = predict_face_emotion(temp_image_path)
        if "error" in face_result:
            logging.warning(f"Face model error: {face_result['error']}")
            # This one is more serious, if no face is found, we should tell the user
            if "No face" in face_result["error"]:
                raise HTTPException(status_code=400, detail=face_result["error"])

        # 4. --- FUSION LAYER ---
        # This is the advanced part from your plan
        fused_result = get_fused_emotion(text_result, voice_result, face_result)

        return fused_result

    except Exception as e:
        logging.error(f"Error in advanced endpoint: {e}")
        # Check if it's an exception we already raised
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean up all temporary files
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)
        logging.info("Cleaned up temporary files.")

# This line lets you run the file directly
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)