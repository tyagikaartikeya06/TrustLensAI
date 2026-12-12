import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\nus_legitimate_manual_review_v1.csv"

df = pd.read_csv(p, dtype={"manual_label": "string", "review_reason": "string"})

decisions = {
    1: ("legitimate", "Ordinary personal conversation"),
    2: ("legitimate", "Conversational narrative"),
    3: ("excluded", "Non-English poetry"),
    4: ("legitimate", "Personal conversation"),
    5: ("legitimate", "Ordinary workplace conversation"),
    6: ("legitimate", "Informal personal conversation"),
    7: ("excluded", "Hindi transliteration"),
    8: ("legitimate", "Casual conversation"),
    9: ("spam_marketing", "Promotional message"),
    10: ("legitimate", "Personal conversation")
}

for rid, (label, reason) in decisions.items():
    mask = df["review_id"] == rid
    df.loc[mask, "manual_label"] = label
    df.loc[mask, "review_reason"] = reason

df.to_csv(p, index=False, encoding="utf-8-sig")

print("Updated first 10 records successfully.")
print(df[df["review_id"].between(1, 10)][
    ["review_id", "manual_label", "review_reason"]
].to_string(index=False))
