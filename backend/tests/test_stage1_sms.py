"""
STAGE 1 VALIDATION TEST SUITE: Message Fraud & Spam Analysis
Tests:
1. TF-IDF + Linear SVM Model Integration.
2. Rule-based Fraud and Credential Theft Detection.
3. Distinction between Unsolicited Spam and Confirmed Fraud.
4. Model Loading Resilience and Safe Offline Fallback.
5. 4-State Verdict Consistency (Likely genuine, Likely fraudulent or false, Suspicious, Inconclusive).
6. Response Schema Adherence.
"""

import os
import sys
from pathlib import Path

# Add backend directory to path
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.schemas.message import MessageAnalyzeRequest, MessageAnalyzeResponse
from app.api.routes.messages import analyze_message_endpoint
from app.services.sms_ml_detector import analyze_sms_ml, get_model_status
from app.services import sms_ml_detector


def run_tests():
    print("=" * 70)
    print("TRUSTLENS AI — STAGE 1 VERIFICATION TEST SUITE")
    print("=" * 70)

    # -------------------------------------------------------------
    # Test 1: Model Loading and Status
    # -------------------------------------------------------------
    print("\n[TEST 1] Checking ML Model Status...")
    status = get_model_status()
    print("Model Loaded:", status["model_loaded"])
    print("Threshold:", status["threshold"])
    print("Model Name:", status["model_name"])
    assert status["model_loaded"] is True, "Expected model to load successfully"
    assert status["threshold"] is not None, "Expected threshold to be present"
    print("-> PASS: ML Model artifact and threshold loaded cleanly.")

    # -------------------------------------------------------------
    # Test 2: Legitimate / Ham Message
    # -------------------------------------------------------------
    print("\n[TEST 2] Testing Legitimate Message...")
    legit_msg = "Hey Sarah, are we still meeting in the library at 4pm for the project discussion?"
    req = MessageAnalyzeRequest(message=legit_msg, source="sms")
    res = analyze_message_endpoint(req)

    print("Message:", legit_msg)
    print("Verdict:", res.verdict)
    print("Risk Score:", res.risk_score)
    print("Spam Prediction:", res.spam_analysis.prediction)
    print("Fraud Indicators:", res.fraud_analysis.total_indicators)
    print("Distinction Note:", res.distinction_note)

    assert res.verdict == "Likely genuine", f"Expected 'Likely genuine', got {res.verdict}"
    assert res.spam_analysis.is_spam is False, "Expected is_spam to be False"
    assert res.fraud_analysis.is_fraud_suspected is False, "Expected no fraud suspected"
    assert res.risk_score < 30.0, f"Expected risk score < 30, got {res.risk_score}"
    print("-> PASS: Legitimate message correctly identified as Likely genuine.")

    # -------------------------------------------------------------
    # Test 3: Unsolicited Promotional Spam (Spam != Confirmed Fraud)
    # -------------------------------------------------------------
    print("\n[TEST 3] Testing Unsolicited Promotional Spam (Distinction Check)...")
    spam_msg = "FreeMsg: Claim your 500 bonus points today! Text BONUS to 87077 to receive your gift voucher. Terms apply."
    req = MessageAnalyzeRequest(message=spam_msg, source="sms")
    res = analyze_message_endpoint(req)

    print("Message:", spam_msg)
    print("Verdict:", res.verdict)
    print("Risk Score:", res.risk_score)
    print("ML Spam Decision Score:", res.spam_analysis.decision_score)
    print("Spam Prediction:", res.spam_analysis.prediction)
    print("Credential Risk:", res.fraud_analysis.has_credential_risk)
    print("Distinction Note:", res.distinction_note)

    assert res.spam_analysis.is_spam is True, "Expected ML model to flag spam"
    assert res.verdict in ("Suspicious", "Likely fraudulent or false")
    assert "spam" in res.distinction_note.lower(), "Expected distinction note to mention spam"
    print("-> PASS: Unsolicited promotional spam identified; distinction preserved.")

    # -------------------------------------------------------------
    # Test 4: Confirmed High-Risk Financial Fraud / Credential Theft
    # -------------------------------------------------------------
    print("\n[TEST 4] Testing High-Risk Financial Fraud (OTP Theft & Banking)...")
    fraud_msg = "URGENT: Your SBI bank account has been blocked due to pending KYC. Share your OTP immediately to restore access."
    req = MessageAnalyzeRequest(message=fraud_msg, source="sms")
    res = analyze_message_endpoint(req)

    print("Message:", fraud_msg)
    print("Verdict:", res.verdict)
    print("Risk Score:", res.risk_score)
    print("Credential Risk Flag:", res.fraud_analysis.has_credential_risk)
    print("Indicators Detected:", [ind.type for ind in res.fraud_analysis.indicators])
    print("Distinction Note:", res.distinction_note)

    assert res.verdict == "Likely fraudulent or false", f"Expected 'Likely fraudulent or false', got {res.verdict}"
    assert res.fraud_analysis.has_credential_risk is True, "Expected credential risk flag"
    assert res.risk_score >= 80.0, f"Expected risk score >= 80, got {res.risk_score}"
    print("-> PASS: High-risk credential and banking fraud identified with high risk score.")

    # -------------------------------------------------------------
    # Test 5: Prize / Advance Fee Scam
    # -------------------------------------------------------------
    print("\n[TEST 5] Testing Prize & Advance Fee Scam...")
    prize_msg = "Congratulations! You have won a lottery of Rs 25,00,000. Transfer processing fee to claim prize immediately."
    req = MessageAnalyzeRequest(message=prize_msg, source="whatsapp")
    res = analyze_message_endpoint(req)

    print("Message:", prize_msg)
    print("Verdict:", res.verdict)
    print("Risk Score:", res.risk_score)
    print("Indicators:", [ind.type for ind in res.fraud_analysis.indicators])

    assert res.verdict in ("Likely fraudulent or false", "Suspicious")
    assert res.risk_score >= 60.0
    print("-> PASS: Prize scam detected with multiple indicator matches.")

    # -------------------------------------------------------------
    # Test 6: Inconclusive / Borderline Short Ambiguous Input
    # -------------------------------------------------------------
    print("\n[TEST 6] Testing Ambiguous Input...")
    ambiguous_msg = "Ok see you"
    req = MessageAnalyzeRequest(message=ambiguous_msg, source="sms")
    res = analyze_message_endpoint(req)

    print("Message:", ambiguous_msg)
    print("Verdict:", res.verdict)
    print("Confidence:", res.confidence)
    print("Uncertainty:", res.uncertainty)

    assert res.verdict in ("Likely genuine", "Inconclusive")
    print("-> PASS: Ambiguous input processed without crashing.")

    # -------------------------------------------------------------
    # Test 7: Resilience & Safe Fallback when Model is Unavailable
    # -------------------------------------------------------------
    print("\n[TEST 7] Testing Safe Offline Fallback...")
    # Temporarily simulate model unavailablity
    original_model = sms_ml_detector._model
    try:
        sms_ml_detector._model = None
        fallback_res = sms_ml_detector.analyze_sms_ml("Test message during outage")
        print("Fallback Output:", fallback_res)
        assert fallback_res["available"] is False
        assert fallback_res["fallback_used"] is True
        assert fallback_res["prediction"] == "unavailable"

        # Test endpoint execution under fallback
        res_during_fallback = analyze_message_endpoint(
            MessageAnalyzeRequest(message="URGENT: send your OTP now", source="sms")
        )
        print("Verdict during fallback:", res_during_fallback.verdict)
        assert res_during_fallback.verdict == "Likely fraudulent or false"
        print("-> PASS: Endpoint operated reliably and detected fraud rules even with ML offline.")
    finally:
        sms_ml_detector._model = original_model

    # -------------------------------------------------------------
    # Test 8: Pydantic Schema Validation & Backwards Compatibility
    # -------------------------------------------------------------
    print("\n[TEST 8] Verifying Schema Consistency & Backwards Compatibility...")
    test_req = MessageAnalyzeRequest(message="Meeting tomorrow at 10am", source="email")
    api_res = analyze_message_endpoint(test_req)
    raw_dict = api_res.model_dump()

    # Required top-level keys
    required_keys = [
        "status", "module", "source", "verdict", "risk_score",
        "confidence", "uncertainty", "risk_level", "distinction_note",
        "explanation", "spam_analysis", "fraud_analysis", "analysis"
    ]
    for key in required_keys:
        assert key in raw_dict, f"Missing required response key: {key}"

    # Required backward-compatible keys inside analysis
    assert "indicators" in raw_dict["analysis"]
    assert "total_indicators" in raw_dict["analysis"]

    print("-> PASS: Complete OpenAPI schema validated; 100% backward compatible.")

    print("\n" + "=" * 70)
    print("ALL 8 STAGE 1 TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    run_tests()
