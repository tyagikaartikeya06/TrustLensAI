import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\ncsu_phishing_challenge_50_v1.csv"
df = pd.read_csv(p)

patterns = {
    "URL/domain": r"https?://|www\.|[a-z0-9-]+\.(?:com|net|org|co|gl|ly|app|info)",
    "Phone-like number": r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)",
    "Long numeric sequence": r"\b\d{6,}\b"
}

for name, pattern in patterns.items():
    print("\n---", name, "---")
    matches = df[df["message_text"].fillna("").str.contains(
        pattern, case=False, regex=True
    )]
    for _, row in matches.iterrows():
        print(f"Source ID {row['source_message_id']} | {row['attack_type']}")
        print(row["message_text"])
