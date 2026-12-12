import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\ncsu_phishing_challenge_50_redacted_v1.csv"
df = pd.read_csv(p)

def fix_domains(text):
    return re.sub(
        r"(?i)\b([a-z0-9-]+)\.([a-z0-9.-]+)\b",
        lambda m: m.group(1) + "[.]" + m.group(2).replace(".", "[.]"),
        str(text)
    )

df["message_text"] = df["message_text"].map(fix_domains)
df.to_csv(p, index=False, encoding="utf-8-sig")

domain_pattern = r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b"
active_links = df["message_text"].str.contains(
    r"https?://|www\.", case=False, regex=True
).sum()
remaining = df["message_text"].str.contains(
    domain_pattern, case=False, regex=True
).sum()

print("Rows:", len(df))
print("Active links:", active_links)
print("Remaining ordinary domain patterns:", remaining)
print("Saved:", p)
