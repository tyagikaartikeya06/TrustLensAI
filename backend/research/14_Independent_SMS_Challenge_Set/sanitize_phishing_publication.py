import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
src = folder + r"\ncsu_phishing_challenge_50_v1.csv"
df = pd.read_csv(src)

def sanitize(text):
    text = str(text)

    # Defang URLs and domains
    text = re.sub(r"https?://", "hxxps://", text, flags=re.I)
    text = re.sub(r"\bwww\.", "www[.]", text, flags=re.I)

    # Defang common URL-only domains and shortened links
    text = re.sub(
        r"\b([a-z0-9-]+)\.(com|net|org|co|gl|ly|app|info|live|web\.app)\b",
        r"\1[.]\2",
        text,
        flags=re.I
    )

    # Redact personal names identified during manual inspection
    text = re.sub(r"\bLisa\b", "[NAME]", text, flags=re.I)
    text = re.sub(r"\bEkaterina\s+Zemtsovskaya\b", "[NAME]", text, flags=re.I)

    # Redact credential-like fields
    text = re.sub(
        r"(?i)(username\s*:\s*)\S+",
        r"\1[REDACTED]",
        text
    )
    text = re.sub(
        r"(?i)((?:password|p\*+word|login code|new login code)\s*:\s*)\S+",
        r"\1[REDACTED]",
        text
    )

    # Redact tracking and parcel references
    text = re.sub(
        r"(?i)(tracking number|pack(?:age)?\.?\s*(?:no|number)|order)\s*[:#]?\s*[A-Z0-9*-]{6,}",
        r"\1 [REDACTED]",
        text
    )

    # Redact IP-like addresses
    text = re.sub(
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        "[IP_REDACTED]",
        text
    )

    # Redact account balances and monetary values where they appear
    text = re.sub(
        r"(?i)(balance|remaining value|assets|usable|total)\s*[:=]?\s*[\d,]+(?:\.\d+)?",
        r"\1 [REDACTED]",
        text
    )

    return text

df["original_message_text"] = df["message_text"]
df["message_text"] = df["message_text"].map(sanitize)
df["privacy_review"] = "automated_redaction_manual_review_required"

out = folder + r"\ncsu_phishing_challenge_50_redacted_v1.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")

print("Publication records:", len(df))
print("Original research file preserved:", True)
print("Redacted file:", out)
print("\nSample sanitized records:")
print(df[["source_message_id", "message_text"]].head(5).to_string(index=False))
