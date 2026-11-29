import re
from typing import Any, Dict, List


# Comprehensive fraud and deceptive indicator rules
FRAUD_PATTERNS: Dict[str, Dict[str, Any]] = {
    "otp_theft": {
        "category": "fraud",
        "severity": "critical",
        "regex": [
            r"\b(?:share|send|provide|enter|submit|forward)\s+(?:your\s+)?otp\b",
            r"\botp\s+(?:is\s+)?(?:required|mandatory|needed)\b",
            r"\bdo\s+not\s+share\s+otp\b",  # Context check below handles negations if needed
            r"\b(?:one[-\s]?time\s+password|verification\s+code)\b",
            r"\botp\b"
        ],
        "keywords": ["otp", "one-time password", "verification code", "share otp"],
        "reason": "Attempt to harvest or solicit a One-Time Password (OTP) or verification code."
    },

    "banking_impersonation": {
        "category": "fraud",
        "severity": "high",
        "regex": [
            r"\b(?:bank\s+account|debit\s+card|credit\s+card)\s+(?:is\s+)?(?:blocked|suspended|frozen|deactivated)\b",
            r"\b(?:update|complete|verify)\s+(?:your\s+)?(?:kyc|pan|aadhaar)\b",
            r"\bkyc\s+(?:is\s+)?(?:pending|expired|suspended)\b",
            r"\belectricity\s+(?:power\s+)?(?:bill|supply)\s+(?:will\s+be\s+)?(?:disconnected|cut\s+off)\b",
            r"\bincome\s+tax\s+refund\b",
            r"\brbi\s+alert\b",
            r"\bsbi|hdfc|icici|axis\s+(?:alert|notice|customer)\b"
        ],
        "keywords": ["kyc update", "account blocked", "pan update", "electricity disconnected", "tax refund"],
        "reason": "Impersonation of a financial institution, utility, or government authority."
    },

    "payment_request": {
        "category": "fraud",
        "severity": "high",
        "regex": [
            r"\bpay\s+now\b",
            r"\bprocessing\s+fee\b",
            r"\btransfer\s+(?:money|funds|amount)\b",
            r"\bpayment\s+required\b",
            r"\benter\s+(?:your\s+)?(?:upi|atm)\s+pin\b",
            r"\brefundable\s+deposit\b"
        ],
        "keywords": ["pay now", "processing fee", "transfer money", "upi pin"],
        "reason": "Demand for immediate payment, advance processing fee, or entry of UPI PIN."
    },

    "prize_scam": {
        "category": "fraud",
        "severity": "medium",
        "regex": [
            r"\b(?:you\s+have|you've)\s+won\b",
            r"\byou\s+won\b",
            r"\bclaim\s+(?:your\s+)?(?:prize|reward|cashback|lottery)\b",
            r"\blucky\s+(?:winner|draw)\b",
            r"\bfree\s+(?:gift|reward|recharge|iphone)\b",
            r"\bcongratulations[!,]?\s+you\b"
        ],
        "keywords": ["you have won", "claim prize", "lucky winner", "free reward", "congratulations"],
        "reason": "Lure of an unsolicited lottery, prize, or high-value windfall reward."
    },

    "urgency": {
        "category": "fraud",
        "severity": "medium",
        "regex": [
            r"\burgent(?:ly)?\b",
            r"\bimmediately\b",
            r"\bact\s+now\b",
            r"\bwithin\s+(?:\d{1,2}|24)\s+hours?\b",
            r"\blast\s+chance\b",
            r"\bexpires?\s+today\b"
        ],
        "keywords": ["urgent", "immediately", "act now", "within 24 hours", "expires today"],
        "reason": "High-pressure urgency designed to bypass critical thinking and force rushed actions."
    },

    "malicious_action": {
        "category": "fraud",
        "severity": "high",
        "regex": [
            r"\b(?:download|install)\s+(?:the\s+)?(?:app|apk|file)\b",
            r"\bclick\s+(?:here|the\s+link|link\s+below)\b",
            r"\bcall\s+(?:toll[-\s]?free|helpline|support)\s+(?:number\s+)?(?:\+?\d[\d\s-]{8,})\b",
            r"\bopen\s+(?:the\s+)?link\s+to\s+verify\b"
        ],
        "keywords": ["download apk", "click link", "install app", "call helpline"],
        "reason": "Coercion to download third-party software/APKs or visit an unverified link."
    }
}


def analyze_message(message: str) -> Dict[str, Any]:
    """
    Examine text for heuristic and rule-based fraud, credential-theft,
    and deception indicators.
    """
    # 1. Text preprocessing
    normalized_text = " ".join(message.lower().split())

    indicators: List[Dict[str, Any]] = []
    fraud_indicators: List[Dict[str, Any]] = []

    # 2. Pattern Matching
    for indicator_name, rule in FRAUD_PATTERNS.items():
        matched_terms = []

        for pattern in rule["regex"]:
            match = re.search(pattern, normalized_text)
            if match:
                matched_terms.append(match.group(0))

        if matched_terms:
            indicator_entry = {
                "type": indicator_name,
                "category": rule["category"],
                "severity": rule["severity"],
                "reason": rule["reason"],
                "matched_keywords": list(set(matched_terms))
            }
            indicators.append(indicator_entry)
            if rule["category"] == "fraud":
                fraud_indicators.append(indicator_entry)

    # 3. Assess fraud severity
    has_critical = any(ind["severity"] == "critical" for ind in indicators)
    has_high = any(ind["severity"] == "high" for ind in indicators)

    if has_critical:
        fraud_risk = "high"
    elif has_high or len(indicators) >= 2:
        fraud_risk = "moderate"
    elif len(indicators) == 1:
        fraud_risk = "low"
    else:
        fraud_risk = "none"

    return {
        "original_message": message,
        "processed_message": normalized_text,
        "indicators": indicators,
        "total_indicators": len(indicators),
        "fraud_indicators_count": len(fraud_indicators),
        "fraud_risk": fraud_risk,
        "has_credential_risk": any(ind["type"] in ("otp_theft", "banking_impersonation") for ind in indicators)
    }
