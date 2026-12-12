import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\nus_legitimate_challenge_50_draft_v1.csv"
df = pd.read_csv(p)

patterns = {
    "URL": r"https?://|www\.",
    "Email": r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    "Phone-like number": r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
    "Long numeric sequence": r"\b\d{6,}\b",
    "Possible account/card reference": r"\b(?:account|card|a/c|acct|bank)\b",
}

print("Privacy scan results:")
for name, pattern in patterns.items():
    mask = df["message_text"].fillna("").str.contains(
        pattern, case=False, regex=True
    )
    print(f"{name}: {int(mask.sum())} messages")

print("\nPotentially identifying names/places need human review.")
print("\nAll 50 messages for final privacy inspection:")
for _, row in df.iterrows():
    print(f"{row['challenge_record_id']:02d} | {row['message_text']}")
