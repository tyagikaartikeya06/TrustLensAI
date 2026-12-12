import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\nus_legitimate_manual_review_v1.csv"
df = pd.read_csv(p, dtype={"manual_label": "string", "review_reason": "string"})

decisions = {
    31: ("legitimate", "Ordinary conversation about photos"),
    32: ("legitimate", "Personal conversation"),
    33: ("legitimate", "Travel coordination"),
    34: ("legitimate", "Casual entertainment conversation"),
    35: ("legitimate", "Personal statement"),
    36: ("legitimate", "Meeting coordination"),
    37: ("legitimate", "Academic conversation"),
    38: ("legitimate", "Educational question"),
    39: ("legitimate", "Birthday greeting"),
    40: ("legitimate", "Personal conversation"),
    41: ("uncertain", "Meaning unclear"),
    42: ("legitimate", "Academic conversation"),
    43: ("legitimate", "Conversational question"),
    44: ("legitimate", "Volunteer and camp discussion"),
    45: ("legitimate", "Ordinary personal conversation"),
    46: ("spam_marketing", "Promotional-style branded message"),
    47: ("uncertain", "ATM reference; context insufficient"),
    48: ("legitimate", "Ordinary conversation about recordings"),
    49: ("legitimate", "Travel coordination"),
    50: ("legitimate", "Personal call coordination")
}

for rid, (label, reason) in decisions.items():
    mask = df["review_id"] == rid
    df.loc[mask, "manual_label"] = label
    df.loc[mask, "review_reason"] = reason

df.to_csv(p, index=False, encoding="utf-8-sig")

print("Updated records 31–50.")
print(df[df["review_id"].between(31, 50)][
    ["review_id", "manual_label"]
].to_string(index=False))
print("\nReview totals:")
print(df["manual_label"].value_counts().to_string())
