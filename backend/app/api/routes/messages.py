from fastapi import APIRouter

from app.schemas.message import (
    MessageAnalyzeRequest,
    MessageAnalyzeResponse,
    SpamAnalysisResult,
    FraudAnalysisResult,
    IndicatorItem,
    MessageAnalysisDetail
)
from app.services.message_detector import analyze_message
from app.services.sms_ml_detector import analyze_sms_ml

router = APIRouter(prefix="/messages")


@router.post("/analyze", response_model=MessageAnalyzeResponse)
def analyze_message_endpoint(request: MessageAnalyzeRequest):
    """
    Unified Message Analysis Endpoint:
    Combines trained TF-IDF + Linear SVM spam classification with
    deterministic fraud indicator rules, while preserving the critical
    academic distinction between unsolicited spam and confirmed financial fraud.
    """
    # 1. Evaluate heuristic fraud rules
    fraud_result = analyze_message(request.message)

    # 2. Evaluate ML spam classifier (with safe fallback)
    ml_result = analyze_sms_ml(request.message)

    is_spam = ml_result.get("is_spam", False)
    ml_available = ml_result.get("available", False)
    decision_score = ml_result.get("decision_score")
    threshold = ml_result.get("threshold", 0.0)

    total_indicators = fraud_result.get("total_indicators", 0)
    fraud_indicators_count = fraud_result.get("fraud_indicators_count", 0)
    has_credential_risk = fraud_result.get("has_credential_risk", False)
    fraud_risk = fraud_result.get("fraud_risk", "none")

    # 3. Evidence-Grounded Verdict Synthesis & Academic Distinction
    # Case A: Critical / High-Risk Fraud (Credential theft, OTP, banking extortion)
    if has_credential_risk or fraud_risk == "high":
        verdict = "Likely fraudulent or false"
        base_score = 80.0 + (10.0 if is_spam else 0.0) + min(6.0, total_indicators * 2.0)
        risk_score = round(min(98.0, base_score), 1)
        confidence = 90.0
        uncertainty = 10.0
        risk_level = "elevated_risk"
        distinction_note = (
            "High-risk fraud indicators detected (credential theft or financial impersonation). "
            "This is classified as a suspected fraud attempt, beyond typical unsolicited spam."
        )
        explanation = (
            "This message displays critical fraud signatures, such as requesting sensitive authentication "
            "codes or impersonating financial authorities. Legitimate institutions never solicit OTPs or "
            "passwords over unsolicited messages."
        )

    # Case B: Spam detected by ML model, but NO confirmed fraud indicators
    elif is_spam and fraud_indicators_count == 0:
        verdict = "Suspicious"
        # Decision score scales the promotional risk
        norm_factor = max(0.0, min(15.0, (decision_score - threshold) * 5.0)) if decision_score else 5.0
        risk_score = round(min(68.0, 50.0 + norm_factor), 1)
        confidence = 82.0
        uncertainty = 18.0
        risk_level = "potentially_suspicious"
        distinction_note = (
            "Classified as unsolicited promotional spam based on statistical and linguistic patterns. "
            "No specific financial fraud or credential-theft indicators were detected."
        )
        explanation = (
            "The text matches statistical patterns characteristic of unsolicited bulk or promotional SMS. "
            "While typical of spam marketing, no direct credential theft or financial extortion indicators "
            "were identified."
        )

    # Case C: Moderate fraud indicators (e.g. pressure urgency or prize lure)
    elif fraud_indicators_count > 0:
        verdict = "Suspicious"
        base_score = 52.0 + (12.0 if is_spam else 0.0) + (total_indicators * 4.0)
        risk_score = round(min(78.0, base_score), 1)
        confidence = 78.0
        uncertainty = 22.0
        risk_level = "potentially_suspicious"
        distinction_note = (
            "Deceptive urgency or reward indicators detected. While not conclusively confirmed fraud, "
            "these traits are commonly employed in social-engineering attacks."
        )
        explanation = (
            "The message employs psychological pressure tactics (such as artificial urgency or prize lures) "
            "frequently seen in scam campaigns. Verify independently through official channels."
        )

    # Case D: Inconclusive / Borderline classification
    elif ml_available and decision_score is not None and abs(decision_score - threshold) < 0.08:
        verdict = "Inconclusive"
        risk_score = 42.0
        confidence = 52.0
        uncertainty = 48.0
        risk_level = "inconclusive"
        distinction_note = (
            "Classification score is situated directly at the decision boundary with no heuristic indicators. "
            "Evidence is insufficient to reach a conclusive determination."
        )
        explanation = (
            "The message exhibits neutral linguistic features near the decision boundary. Neither spam "
            "characteristics nor definitive legitimate patterns could be confirmed with sufficient confidence."
        )

    # Case E: ML Fallback Active and No Heuristic Indicators
    elif not ml_available and total_indicators == 0:
        verdict = "Inconclusive"
        risk_score = 35.0
        confidence = 50.0
        uncertainty = 50.0
        risk_level = "inconclusive"
        distinction_note = (
            "ML spam classifier is offline; rule evaluation detected no known fraud indicators. "
            "Assessment is preliminary due to limited diagnostic coverage."
        )
        explanation = (
            "No rule-based fraud indicators were detected. However, because the ML model is currently "
            "unavailable, this assessment carries elevated uncertainty."
        )

    # Case F: Likely Genuine (ML confirms ham, zero fraud indicators)
    else:
        verdict = "Likely genuine"
        # Safe baseline score between 5.0 and 20.0
        offset = max(0.0, min(10.0, abs(decision_score) * 2.0)) if decision_score is not None else 5.0
        risk_score = round(max(5.0, 18.0 - offset), 1)
        confidence = 86.0
        uncertainty = 14.0
        risk_level = "no_known_indicators_detected"
        distinction_note = (
            "Neither unsolicited spam patterns nor known financial fraud indicators were identified in this message."
        )
        explanation = (
            "The message structure and vocabulary align with standard conversational communication. "
            "No indicators from known fraud rule sets were detected. (Note: this is not an absolute safety guarantee)."
        )

    # 4. Format structured sub-components
    spam_analysis = SpamAnalysisResult(
        available=ml_result.get("available", False),
        fallback_used=ml_result.get("fallback_used", False),
        prediction=ml_result.get("prediction", "unavailable"),
        is_spam=is_spam,
        decision_score=decision_score,
        threshold=threshold,
        margin=ml_result.get("margin"),
        model=ml_result.get("model", "TF-IDF + Linear SVM"),
        dataset=ml_result.get("dataset", "UCI SMS Spam Collection"),
        message=ml_result.get("message", "")
    )

    formatted_indicators = [
        IndicatorItem(
            type=ind["type"],
            category=ind.get("category", "fraud"),
            severity=ind.get("severity", "medium"),
            reason=ind["reason"],
            matched_keywords=ind.get("matched_keywords")
        )
        for ind in fraud_result.get("indicators", [])
    ]

    fraud_analysis = FraudAnalysisResult(
        is_fraud_suspected=fraud_indicators_count > 0,
        fraud_risk=fraud_risk,
        total_indicators=total_indicators,
        has_credential_risk=has_credential_risk,
        indicators=formatted_indicators
    )

    analysis_detail = MessageAnalysisDetail(
        original_message=fraud_result["original_message"],
        processed_message=fraud_result["processed_message"],
        indicators=fraud_result["indicators"],
        total_indicators=total_indicators,
        fraud_indicators_count=fraud_indicators_count,
        fraud_risk=fraud_risk,
        has_credential_risk=has_credential_risk
    )

    # 5. Return complete, documented response
    return MessageAnalyzeResponse(
        status="success",
        module="message_analysis",
        source=request.source,
        verdict=verdict,
        risk_score=risk_score,
        confidence=confidence,
        uncertainty=uncertainty,
        risk_level=risk_level,
        distinction_note=distinction_note,
        explanation=explanation,
        spam_analysis=spam_analysis,
        fraud_analysis=fraud_analysis,
        analysis=analysis_detail
    )
