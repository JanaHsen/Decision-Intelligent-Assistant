
# CLASSIFIER.PY — ML MODEL LOADING AND PREDICTION

import time
import joblib
import numpy as np
from pathlib import Path
from app.core.config import get_settings


class PriorityClassifier:
    """
    Loads the saved Random Forest + TF-IDF pipeline
    and predicts ticket priority (urgent vs normal).
    """

    def __init__(self):
        settings = get_settings()

        model_path = Path(__file__).resolve().parents[2] / "models" / "priority_model.joblib"
        vectorizer_path = Path(__file__).resolve().parents[2] / "models" / "tfidf_vectorizer.joblib"

        if not model_path.exists():
            raise FileNotFoundError(f"Model not found at {model_path}")
        if not vectorizer_path.exists():
            raise FileNotFoundError(f"Vectorizer not found at {vectorizer_path}")

        self.model = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)

    def predict(self, text: str) -> dict:
        """
        Predict priority for a single tweet.

        Args:
            text: The raw tweet text to classify.

        Returns:
            dict with keys: prediction, confidence, latency_ms
        """
        start = time.time()

        # Clean text the same way we did during training
        clean = self._clean_for_tfidf(text)

        # Transform to TF-IDF vector
        text_vector = self.vectorizer.transform([clean])

        # Predict class and probability
        prediction = self.model.predict(text_vector)[0]
        probabilities = self.model.predict_proba(text_vector)[0]
        confidence = float(np.max(probabilities))

        latency_ms = (time.time() - start) * 1000

        return {
            "prediction": "urgent" if prediction == 1 else "normal",
            "confidence": round(confidence, 4),
            "latency_ms": round(latency_ms, 4),
            "cost_usd":   0.0,
        }

    def _clean_for_tfidf(self, text: str) -> str:
        """
        Apply the same light cleaning used during training:
        remove @mentions, URLs, normalize whitespace.
        Must match Step 5's clean_light() exactly.
        """
        import re
        text = str(text)
        text = re.sub(r'@\S+', '', text)
        text = re.sub(r'http\S+|www\.\S+', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text