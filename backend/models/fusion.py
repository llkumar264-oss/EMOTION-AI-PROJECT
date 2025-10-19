# This is the "Fusion Layer" from your project plan

# Define confidence weights for each model.
WEIGHTS = {
    "text": 0.5,
    "face": 0.3,
    "voice": 0.2
}

# We must map emotions to a common set: angry, happy, sad, neutral
def normalize_scores(text_scores, voice_scores, face_scores):
    """
    Maps all emotion scores to a common set of labels.
    """
    fused_scores = {
        "happy": 0.0,
        "sad": 0.0,
        "angry": 0.0,
        "neutral": 0.0,
        "fear": 0.0,
        "surprise": 0.0,
    }

    # 1. Text Scores (from 'bhadresh-savani/distilbert-base-uncased-emotion')
    fused_scores["sad"] += text_scores.get("sadness", 0.0) * WEIGHTS["text"]
    fused_scores["angry"] += text_scores.get("anger", 0.0) * WEIGHTS["text"]
    fused_scores["happy"] += text_scores.get("joy", 0.0) * WEIGHTS["text"]
    fused_scores["happy"] += text_scores.get("love", 0.0) * WEIGHTS["text"] # 'love' maps to 'happy'
    fused_scores["fear"] += text_scores.get("fear", 0.0) * WEIGHTS["text"]
    fused_scores["surprise"] += text_scores.get("surprise", 0.0) * WEIGHTS["text"]

    # 2. Voice Scores (Mock)
    fused_scores["sad"] += voice_scores.get("sad", 0.0) * WEIGHTS["voice"]
    fused_scores["angry"] += voice_scores.get("angry", 0.0) * WEIGHTS["voice"]
    fused_scores["happy"] += voice_scores.get("happy", 0.0) * WEIGHTS["voice"]
    fused_scores["neutral"] += voice_scores.get("neutral", 0.0) * WEIGHTS["voice"]

    # 3. Face Scores (from DeepFace)
    fused_scores["sad"] += face_scores.get("sad", 0.0) * WEIGHTS["face"]
    fused_scores["angry"] += face_scores.get("angry", 0.0) * WEIGHTS["face"]
    fused_scores["happy"] += face_scores.get("happy", 0.0) * WEIGHTS["face"]
    fused_scores["neutral"] += face_scores.get("neutral", 0.0) * WEIGHTS["face"]
    fused_scores["fear"] += face_scores.get("fear", 0.0) * WEIGHTS["face"]
    fused_scores["surprise"] += face_scores.get("surprise", 0.0) * WEIGHTS["face"]

    return fused_scores

# --- THIS IS THE LINE THAT FIXES THE ERROR ---
# It now correctly accepts 3 arguments
def get_fused_emotion(text_result, voice_result, face_result):
    """
    Takes the results from all 3 models and fuses them.
    """

    fused_scores = normalize_scores(
        text_result.get("scores", {}),
        voice_result.get("scores", {}),
        face_result.get("scores", {})
    )

    if not fused_scores:
        return {"error": "No scores to fuse"}, 400

    dominant_emotion = max(fused_scores, key=fused_scores.get)

    return {
        "dominant_fused_emotion": dominant_emotion,
        "fused_scores": fused_scores,
        "modality_inputs": {
            "text": text_result,
            "voice": voice_result,
            "face": face_result,
        }
    }