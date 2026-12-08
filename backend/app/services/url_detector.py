
import re
import ipaddress
import logging
from pathlib import Path
from urllib.parse import urlsplit

import joblib
import pandas as pd
import shap

from app.ml.feature_extraction.url_features import URLFeatureExtractor


logger = logging.getLogger(__name__)

# --------------------------------------------------
# Load the trained model and SHAP explainer once
# --------------------------------------------------

MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "ml"
    / "models"
    / "random_forest_hostname_grouped.pkl"
)

model = joblib.load(MODEL_PATH)
explainer = shap.TreeExplainer(model)

# Keep the exact feature order used during training.
MODEL_FEATURES = list(model.feature_names_in_)

# Label 0 represents phishing.
PHISHING_CLASS_INDEX = list(model.classes_).index(0)

feature_extractor = URLFeatureExtractor()


# --------------------------------------------------
# Machine Learning assessment
# --------------------------------------------------

def get_ml_assessment(url: str) -> dict:
    features = feature_extractor.extract_features(url)

    # Construct the input using the model's exact feature order.
    feature_values = {
        name: features[name]
        for name in MODEL_FEATURES
    }

    X = pd.DataFrame([feature_values], columns=MODEL_FEATURES)

    prediction = int(model.predict(X)[0])
    probabilities = model.predict_proba(X)[0]

    phishing_probability = float(
        probabilities[PHISHING_CLASS_INDEX]
    )

    legitimate_probability = float(1 - phishing_probability)

    # Generate SHAP explanations for the phishing class.
    explanation_data = {
        "status": "unavailable",
        "message": "SHAP explanation could not be generated."
    }

    try:
        shap_result = explainer(X)
        shap_values = shap_result.values

        # Handle multi-class SHAP output.
        if shap_values.ndim == 3:
            if shap_values.shape[-1] == len(model.classes_):
                shap_values = shap_values[
                    :, :, PHISHING_CLASS_INDEX
                ]
            elif shap_values.shape[1] == len(model.classes_):
                shap_values = shap_values[
                    :, PHISHING_CLASS_INDEX, :
                ]

        contributions = shap_values[0]

        feature_contributions = []

        for index, feature_name in enumerate(MODEL_FEATURES):
            feature_contributions.append({
                "feature": feature_name,
                "feature_value": float(X.iloc[0][feature_name]),
                "shap_value": float(contributions[index])
            })

        # Positive values push the prediction towards phishing.
        phishing_factors = sorted(
            [
                item for item in feature_contributions
                if item["shap_value"] > 0
            ],
            key=lambda item: item["shap_value"],
            reverse=True
        )[:5]

        # Negative values push the prediction away from phishing.
        legitimate_factors = sorted(
            [
                item for item in feature_contributions
                if item["shap_value"] < 0
            ],
            key=lambda item: item["shap_value"]
        )[:5]

        explanation_data = {
            "status": "success",
            "base_value": float(
                shap_result.base_values[0][PHISHING_CLASS_INDEX]
                if getattr(shap_result.base_values, "ndim", 0) == 2
                else shap_result.base_values[PHISHING_CLASS_INDEX]
            ),
            "top_phishing_factors": phishing_factors,
            "top_legitimate_factors": legitimate_factors
        }

    except Exception:
        logger.exception("SHAP explanation generation failed.")

    return {
        "prediction": (
            "phishing" if prediction == 0 else "legitimate"
        ),
        "phishing_probability": round(phishing_probability, 6),
        "legitimate_probability": round(legitimate_probability, 6),
        "explanation": explanation_data
    }


# --------------------------------------------------
# Existing rule-based assessment
# --------------------------------------------------

def analyze_url(url: str) -> dict:
    indicators = []

    cleaned_url = url.strip()

    parsed = urlsplit(
        cleaned_url if "://" in cleaned_url
        else "http://" + cleaned_url
    )

    hostname = parsed.hostname or ""
    lower_url = cleaned_url.lower()

    if parsed.scheme.lower() != "https":
        indicators.append({
            "type": "no_https",
            "reason": "The URL does not use HTTPS encryption."
        })

    try:
        ipaddress.ip_address(hostname)
        is_ip_address = True
    except ValueError:
        is_ip_address = False

    if is_ip_address:
        indicators.append({
            "type": "ip_address",
            "reason": "The URL uses an IP address instead of a domain name."
        })

    suspicious_keywords = [
        "login", "verify", "account", "secure",
        "update", "password", "banking", "wallet"
    ]

    found_keywords = [
        word for word in suspicious_keywords
        if word in lower_url
    ]

    if found_keywords:
        indicators.append({
            "type": "suspicious_keywords",
            "reason": "Potentially sensitive keywords found in the URL.",
            "matched_keywords": found_keywords
        })

    if len(cleaned_url) > 100:
        indicators.append({
            "type": "long_url",
            "reason": "The URL is unusually long."
        })

    shorteners = [
        "bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly"
    ]

    if any(
        hostname.lower() == domain
        or hostname.lower().endswith("." + domain)
        for domain in shorteners
    ):
        indicators.append({
            "type": "shortened_url",
            "reason": "The URL uses a link-shortening service."
        })

    # Run the ML model and SHAP explanation.
    ml_assessment = get_ml_assessment(cleaned_url)

    return {
        "original_url": url,
        "hostname": hostname,
        "indicators": indicators,
        "total_indicators": len(indicators),
        "ml_assessment": ml_assessment
    }
