import pandas as pd
import re
import html
import unicodedata

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\ncsu_phishing_challenge_50_v1.csv"
df = pd.read_csv(p)

def normalize(s):
    s = unicodedata.normalize("NFKC", html.unescape(str(s))).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", s))

print("Records:", len(df))
print("Unique source message IDs:", df["source_message_id"].nunique())
print("Unique normalized messages:", df["message_text"].map(normalize).nunique())
print("Missing manual labels:", df["manual_label"].isna().sum())
print("\nAttack type distribution:")
print(df["attack_type"].value_counts().to_string())

patterns = {
    "URLs/domains": r"https?://|www\.|[a-z0-9-]+\.(?:com|net|org|co|gl|ly|app|info)",
    "Email addresses": r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    "Phone-like numbers": r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)",
    "Long numeric sequences": r"\b\d{6,}\b"
}

print("\nPrivacy and link scan:")
for name, pattern in patterns.items():
    print(name + ":", int(df["message_text"].fillna("").str.contains(
        pattern, case=False, regex=True
    ).sum()))

