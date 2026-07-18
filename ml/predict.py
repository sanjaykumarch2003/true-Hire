"""
Loads the trained TF-IDF + ensemble pipeline and exposes a single
predict_job() function used by the FastAPI app.
"""
import os
import joblib

_MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
_pipeline = joblib.load(_MODEL_PATH)


def predict_job(text: str):
    """
    Returns (label: str, confidence: float)
    label is "Fake" or "Real"; confidence is 0-100.
    """
    proba = _pipeline.predict_proba([text])[0]  # [P(real), P(fake)]
    fake_prob = proba[1]
    label = "Fake" if fake_prob >= 0.5 else "Real"
    confidence = round((fake_prob if label == "Fake" else 1 - fake_prob) * 100, 1)
    return label, confidence
