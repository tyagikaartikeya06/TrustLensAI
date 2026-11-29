import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional
import warnings

import joblib

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "ml" / "models" / "uci_sms" / "linear_svm_threshold_tuned.joblib"
THRESHOLD_PATH = BASE_DIR / "ml" / "models" / "uci_sms" / "linear_svm_threshold.json"

# Cached model and threshold references
_model: Optional[Any] = None
_threshold: Optional[float] = None
_load_attempted: bool = False
_load_error: Optional[str] = None


def _load_model_safe() -> bool:
    """
    Safely load the trained TF-IDF + Linear SVM pipeline and threshold configuration.
    Suppresses cross-version unpickling warnings safely and handles file errors gracefully.
    """
    global _model, _threshold, _load_attempted, _load_error

    if _load_attempted:
        return _model is not None

    _load_attempted = True

    try:
        if not MODEL_PATH.exists():
            _load_error = f"Model artifact not found at {MODEL_PATH}"
            logger.warning(_load_error)
            return False

        if not THRESHOLD_PATH.exists():
            _load_error = f"Threshold config not found at {THRESHOLD_PATH}"
            logger.warning(_load_error)
            return False

        with open(THRESHOLD_PATH, "r", encoding="utf-8") as file:
            threshold_config = json.load(file)

        _threshold = float(threshold_config.get("threshold", 0.0))

        # Safely suppress scikit-learn InconsistentVersionWarning during unpickling
        try:
            from sklearn.exceptions import InconsistentVersionWarning
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=InconsistentVersionWarning)
                _model = joblib.load(MODEL_PATH)
        except Exception:
            _model = joblib.load(MODEL_PATH)

        logger.info("UCI SMS Linear SVM model loaded successfully with threshold %f", _threshold)
        return True

    except Exception as exc:
        _load_error = f"Failed to load ML model: {str(exc)}"
        logger.error(_load_error)
        _model = None
        _threshold = None
        return False


def get_model_status() -> Dict[str, Any]:
    """Return the health and loading status of the ML model."""
    is_ready = _load_model_safe()
    return {
        "model_loaded": is_ready,
        "model_path": str(MODEL_PATH),
        "threshold_path": str(THRESHOLD_PATH),
        "threshold": _threshold if is_ready else None,
        "error": _load_error if not is_ready else None,
        "model_name": "TF-IDF + Linear SVM",
        "dataset": "UCI SMS Spam Collection (5,160 records)"
    }


def analyze_sms_ml(message: str) -> Dict[str, Any]:
    """
    Predict whether an incoming message is spam or ham using the trained Linear SVM model.
    If the model cannot be loaded, gracefully returns a safe fallback response without throwing.
    """
    is_ready = _load_model_safe()

    if not is_ready or _model is None or _threshold is None:
        return {
            "available": False,
            "fallback_used": True,
            "prediction": "unavailable",
            "is_spam": False,
            "decision_score": None,
            "threshold": None,
            "model": "TF-IDF + Linear SVM (Offline Fallback)",
            "dataset": "UCI SMS Spam Collection",
            "message": "ML model is temporarily unavailable; rule-based fallback active.",
            "error_detail": _load_error
        }

    try:
        # Decision function returns distance to the separating hyperplane
        score = float(_model.decision_function([message])[0])
        is_spam = score >= _threshold
        prediction = "spam" if is_spam else "ham"

        # Margin from the tuned threshold
        margin = abs(score - _threshold)

        return {
            "available": True,
            "fallback_used": False,
            "prediction": prediction,
            "is_spam": is_spam,
            "decision_score": round(score, 4),
            "threshold": round(_threshold, 4),
            "margin": round(margin, 4),
            "model": "TF-IDF + Linear SVM",
            "dataset": "UCI SMS Spam Collection",
            "message": "ML classification completed successfully."
        }

    except Exception as exc:
        logger.error("Inference error in analyze_sms_ml: %s", exc)
        return {
            "available": False,
            "fallback_used": True,
            "prediction": "unavailable",
            "is_spam": False,
            "decision_score": None,
            "threshold": _threshold,
            "model": "TF-IDF + Linear SVM",
            "dataset": "UCI SMS Spam Collection",
            "message": f"Inference failed: {str(exc)}"
        }
