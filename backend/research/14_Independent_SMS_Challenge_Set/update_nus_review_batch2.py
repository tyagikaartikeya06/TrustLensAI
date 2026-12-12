import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\nus_legitimate_manual_review_v1.csv"
df = pd.read_csv(p, dtype={"manual_label": "string", "review_reason": "string"})

decisions = {
    11: ("legitimate", "Personal greeting"),
    12: ("legitimate", "Casual reaction"),
    13: ("uncertain", "Bank notification; sender unverified"),
    14: ("legitimate", "Casual personal conversation"),
    15: ("legitimate", "Personal conversation"),
    16: ("legitimate", "Personal conversation"),
    17: ("legitimate", "Casual personal conversation"),
    18: ("legitimate", "Personal conversation"),
    19: ("legitimate", "Casual question"),
    20: ("uncertain", "Technical request; context unverified"),
    21: ("legitimate", "Personal greeting"),
    22: ("legitimate", "Personal conversation"),
    23: ("legitimate", "Ordinary scheduling conversation"),
    24: ("legitimate", "Casual conversation about plans"),
    25: ("legitimate", "Personal conversation"),
    26: ("legitimate", "Casual conversation"),
    27: ("uncertain", "Message intent unclear"),
    28: ("legitimate", "Ordinary service-related complaint"),
    29: ("excluded", "Indonesian language; English-only scope"),
    30: ("legitimate", "Casual travel conversation")
}

for rid, (label, reason) in decisions.items():
    mask = df["review_id"] == rid
    df.loc[mask, "manual_label"] = label
    df.loc[mask, "review_reason"] = reason

df.to_csv(p, index=False, encoding="utf-8-sig")

print("Updated records 11–30.")
print(df[df["review_id"].between(11, 30)][
    ["review_id", "manual_label"]
].to_string(index=False))
print("\nCurrent review totals:")
print(df["manual_label"].value_counts().to_string())
