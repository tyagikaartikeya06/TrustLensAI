import pandas as pd
import re
import html
import unicodedata

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\trustlens_sms_challenge_100_draft_v1.csv"
df = pd.read_csv(p)

# Redact remaining known username
mask = (
    (df["challenge_label"] == "phishing") &
    (df["source_record_id"].astype(str) == "32937")
)
df.loc[mask, "message_text"] = df.loc[mask, "message_text"].str.replace(
    "Rom88", "[REDACTED]", regex=False
)

def normalize(s):
    s = unicodedata.normalize("NFKC", html.unescape(str(s))).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", s))

texts = df["message_text"].fillna("")
normalized = texts.map(normalize)

print("TOTAL RECORDS:", len(df))
print("\nCLASS DISTRIBUTION:")
print(df["challenge_label"].value_counts().to_string())

print("\nINTEGRITY:")
print("Unique messages:", normalized.nunique())
print("Duplicate messages:", int(normalized.duplicated().sum()))
print("Missing texts:", int(df["message_text"].isna().sum()))
print("Missing labels:", int(df["manual_label"].isna().sum()))
print("Cross-class duplicates:", len(
    set(normalized[df["challenge_label"] == "legitimate"]) &
    set(normalized[df["challenge_label"] == "phishing"])
))

print("\nPRIVACY:")
print("Active HTTP/HTTPS links:", int(texts.str.contains(
    r"https?://", case=False, regex=True
).sum()))
print("Email addresses:", int(texts.str.contains(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    case=False, regex=True
).sum()))
print("Remaining username Rom88:", int(texts.str.contains(
    "Rom88", case=False, regex=False
).sum()))
print("Original-message column present:", "original_message_text" in df.columns)

df.to_csv(p, index=False, encoding="utf-8-sig")

print("\nFINAL FILE SAVED:", p)
