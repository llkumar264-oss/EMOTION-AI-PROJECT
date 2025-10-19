from deepface import DeepFace
import logging
import cv2
import numpy as np

logging.getLogger("deepface").setLevel(logging.ERROR)

def predict_face_emotion(image_file_path):
    """
    Analyzes an image file, detects faces, and returns the dominant emotion.
    """
    try:
        # DeepFace analyze function can take an image path directly
        analysis = DeepFace.analyze(
            img_path=image_file_path, 
            actions=['emotion'],
            enforce_detection=True # Make sure it finds a face
        )

        if isinstance(analysis, list):
            analysis = analysis[0]

        dominant_emotion = analysis['dominant_emotion']
        all_scores = analysis['emotion']

        logging.info("DeepFace analysis successful.")

        # Format scores to match our other models (0 to 1)
        total = sum(all_scores.values())
        formatted_scores = {k: v / total for k, v in all_scores.items()}

        return {
            "dominant_emotion": dominant_emotion,
            "scores": formatted_scores
        }

    except ValueError as ve:
        logging.warning(f"No face detected in image: {ve}")
        return {"error": "No face could be detected in the uploaded image."}
    except Exception as e:
        logging.error(f"Error during face analysis: {e}")
        return {"error": str(e)}