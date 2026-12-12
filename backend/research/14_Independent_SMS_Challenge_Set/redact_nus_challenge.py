import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
src = folder + r"\nus_legitimate_challenge_50_draft_v1.csv"
df = pd.read_csv(src)

redactions = {
    2: [(r"\bSarah\b", "[NAME]")],
    5: [(r"\bjeryl sim\b", "[NAME]")],
    8: [(r"\bmanish\b", "[NAME]")]
}

for rid, replacements in redactions.items():
    mask = df["challenge_record_id"] == rid
    for pattern, replacement in replacements:
        df.loc[mask, "message_text"] = df.loc[mask, "message_text"].apply(
            lambda x: re.sub(pattern, replacement, str(x), flags=re.I)
        )

df["privacy_review"] = "manual_screened_text_redaction"

out = folder + r"\nus_legitimate_challenge_50_redacted_v1.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")

print("Redacted publication records:", len(df))
print("Original draft preserved:", True)
print("Redacted names:", sum(len(x) for x in redactions.values()))
print("Saved:", out)
