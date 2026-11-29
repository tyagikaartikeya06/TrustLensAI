
import re
from urllib.parse import urlparse


def analyze_url(url: str) -> dict:

    indicators = []

    # Normalise input
    cleaned_url = url.strip()

    # Add scheme temporarily if missing
    parsed = urlparse(
        cleaned_url if "://" in cleaned_url else "http://" + cleaned_url
    )

    hostname = parsed.hostname or ""
    lower_url = cleaned_url.lower()

    # 1. Check HTTPS
    if parsed.scheme.lower() != "https":
        indicators.append({
            "type": "no_https",
            "reason": "The URL does not use HTTPS encryption."
        })

    # 2. Check IP address as hostname
    ip_pattern = r"^(?:\d{1,3}\.){3}\d{1,3}$"

    if re.match(ip_pattern, hostname):
        indicators.append({
            "type": "ip_address",
            "reason": "The URL uses an IP address instead of a domain name."
        })

    # 3. Check suspicious keywords
    suspicious_keywords = [
        "login", "verify", "account", "secure",
        "update", "password", "banking", "wallet"
    ]

    found_keywords = [
        word for word in suspicious_keywords if word in lower_url
    ]

    if found_keywords:
        indicators.append({
            "type": "suspicious_keywords",
            "reason": "Potentially sensitive keywords found in the URL.",
            "matched_keywords": found_keywords
        })

    # 4. Check unusually long URLs
    if len(cleaned_url) > 100:
        indicators.append({
            "type": "long_url",
            "reason": "The URL is unusually long."
        })

    # 5. Check URL shortening services
    shorteners = [
        "bit.ly", "tinyurl.com", "t.co",
        "is.gd", "cutt.ly"
    ]

    if any(hostname.lower() == domain or hostname.lower().endswith("." + domain)
           for domain in shorteners):
        indicators.append({
            "type": "shortened_url",
            "reason": "The URL uses a link-shortening service."
        })

    return {
        "original_url": url,
        "hostname": hostname,
        "indicators": indicators,
        "total_indicators": len(indicators)
    }
