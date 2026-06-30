import os
import pickle

# We use SentenceTransformers only — lightweight, offline, already cached
try:
    from sentence_transformers import SentenceTransformer
    _ST_AVAILABLE = True
except ImportError:
    _ST_AVAILABLE = False

# Risk label mappings
HIGH_RISK_LABELS = {
    "AWS_CREDENTIALS",
    "JWT_SECRET_ASSIGNMENT",
    "HARDCODED_PASSWORD",
    "API_KEY_ASSIGNMENT",
    "DATABASE_CONN_STRING",
    "CONFIG_SECRET_LEAK",
}

MEDIUM_RISK_LABELS = {
    "INTERNAL_DOCUMENT",
    "MIXED_CONTEXT_LEAK",
}

LABEL_SCORES = {
    **{label: 50 for label in HIGH_RISK_LABELS},
    **{label: 30 for label in MEDIUM_RISK_LABELS},
}


class SemanticDetector:
    """
    Wraps SentenceTransformer + trained LogisticRegression classifier.
    Gracefully degrades if models are unavailable.
    """

    def __init__(self, model_path: str):
        self._ready = False
        self._sentence_model = None
        self._classifier = None

        if not _ST_AVAILABLE:
            print("[SemanticDetector] sentence-transformers not installed — skipping ML.")
            return

        if not os.path.exists(model_path):
            print(f"[SemanticDetector] Model not found at {model_path} — skipping ML.")
            return

        try:
            print("[SemanticDetector] Loading SentenceTransformer (all-MiniLM-L6-v2)...")
            # Uses HuggingFace cache — no re-download if already cached
            self._sentence_model = SentenceTransformer("all-MiniLM-L6-v2")

            print("[SemanticDetector] Loading classifier...")
            with open(model_path, "rb") as f:
                self._classifier = pickle.load(f)

            self._ready = True
            print("[SemanticDetector] ✓ Ready")
        except Exception as e:
            print(f"[SemanticDetector] Failed to load: {e}")

    @property
    def is_ready(self) -> bool:
        return self._ready

    def predict(self, text: str) -> dict:
        """
        Returns: {label, score, ready}
        """
        if not self._ready:
            return {"label": "UNKNOWN", "score": 0, "ready": False}

        try:
            embedding = self._sentence_model.encode([text])
            label = self._classifier.predict(embedding)[0]
            score = LABEL_SCORES.get(label, 0)
            return {"label": label, "score": score, "ready": True}
        except Exception as e:
            print(f"[SemanticDetector] Prediction error: {e}")
            return {"label": "ERROR", "score": 0, "ready": False}
