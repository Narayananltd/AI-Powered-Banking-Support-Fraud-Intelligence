# Module 2: Banking Intent Classification Service

from functools import lru_cache
from pathlib import Path

from src.data_loader import load_intent_model


@lru_cache(maxsize=1)
def get_intent_model():
    """Load the trained intent classification pipeline."""
    return load_intent_model()


def classify_intent(query, review_threshold=0.60):
    """
    Predict the intent of a banking support query.

    Returns:
        dict containing predicted intent, confidence,
        review recommendation and class probabilities.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a valid banking query.")

    model = get_intent_model()

    probabilities = model.predict_proba([query])[0]
    classes = model.classes_

    best_index = probabilities.argmax()

    predicted_intent = str(classes[best_index])
    confidence = float(probabilities[best_index])

    class_confidence = {
        str(label): round(float(probability), 4)
        for label, probability in zip(classes, probabilities)
    }

    return {
        "predicted_intent": predicted_intent,
        "confidence": round(confidence, 4),
        "confidence_percent": round(confidence * 100, 2),
        "human_review_required": confidence < review_threshold,
        "review_threshold": review_threshold,
        "class_confidence": class_confidence
    }
