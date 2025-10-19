from transformers import pipeline
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)

# Load the pre-trained model once when the server starts
try:
    text_classifier = pipeline(
        "text-classification", 
        model="bhadresh-savani/distilbert-base-uncased-emotion", 
        return_all_scores=True
    )
    logging.info("Hugging Face text model loaded successfully.")
except Exception as e:
    logging.error(f"Error loading text model: {e}")
    text_classifier = None

def predict_text_emotion(text_input):
    """
    Predicts emotion from a text string.
    """
    if not text_classifier:
        return {"error": "Text model not loaded"}, 500

    try:
        predictions = text_classifier(text_input)
        formatted_scores = {p['label']: p['score'] for p in predictions[0]}
        dominant_emotion = max(formatted_scores, key=formatted_scores.get)

        return {
            "dominant_emotion": dominant_emotion,
            "scores": formatted_scores
        }

    except Exception as e:
        logging.error(f"Error during text prediction: {e}")
        return {"error": str(e)}, 500