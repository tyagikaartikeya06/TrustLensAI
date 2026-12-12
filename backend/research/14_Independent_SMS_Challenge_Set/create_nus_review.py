import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
df = pd.read_csv(folder + r"\nus_sms_nonoverlap_unique_v2.csv")

def suitable(text):
    t = str(text).strip()
    if not 15 <= len(t) <= 180:
        return False
    if re.search(r"https?://|www\.|bit\.ly|tinyurl|t\.co", t, re.I):
        return False
    if re.search(r"\b(?:call|text|sms)\s*[:+]?\s*\+?\d[\d\s-]{6,}", t, re.I):
        return False
    if re.search(r"\b(?:win|winner|prize|claim|free entry|offer expires|discount|promo code|buy now|subscribe|unsubscribe|loan approved)\b", t, re.I):
        return False
    return True

review = df[df["message_text"].map(suitable)].copy()
review = review.sample(frac=1, random_state=42).head(300)
review.insert(0, "review_id", range(1, len(review) + 1))
review["manual_label"] = "pending"
review["review_reason"] = ""

out = folder + r"\nus_legitimate_manual_review_v1.csv"
review.to_csv(out, index=False, encoding="utf-8-sig")

print("Suitable screening candidates:", len(review))
print("Manual labels assigned automatically: 0")
print("Saved review sheet:", out)
print("\nFirst 10 candidates:")
print(review[["review_id", "message_text"]].head(10).to_string(index=False))
