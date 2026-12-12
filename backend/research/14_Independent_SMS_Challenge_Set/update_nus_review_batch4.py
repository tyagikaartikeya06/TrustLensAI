import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\nus_legitimate_manual_review_v1.csv"
df = pd.read_csv(p, dtype={"manual_label": "string", "review_reason": "string"})

decisions = {
    51: ("legitimate", "Personal scheduling conversation"),
    52: ("legitimate", "Academic conversation"),
    53: ("uncertain", "Meaning unclear"),
    54: ("excluded", "Non-English message"),
    55: ("legitimate", "Personal conversation"),
    56: ("uncertain", "Forwarded contact details; context unverified"),
    57: ("uncertain", "Incomplete or unclear wording"),
    58: ("legitimate", "Casual social conversation"),
    59: ("legitimate", "Informal personal conversation"),
    60: ("legitimate", "Travel coordination"),
    61: ("legitimate", "Personal request"),
    62: ("legitimate", "Academic scheduling conversation"),
    63: ("legitimate", "Personal discussion about books"),
    64: ("legitimate", "Ordinary daily-life conversation"),
    65: ("legitimate", "Personal scheduling conversation"),
    66: ("legitimate", "Casual conversation"),
    67: ("legitimate", "Ordinary personal response"),
    68: ("legitimate", "Personal conversation"),
    69: ("legitimate", "Casual question"),
    70: ("legitimate", "Location-related conversation")
}

for rid, (label, reason) in decisions.items():
    mask = df["review_id"] == rid
    df.loc[mask, "manual_label"] = label
    df.loc[mask, "review_reason"] = reason

df.to_csv(p, index=False, encoding="utf-8-sig")

print("Updated records 51–70.")
print(df[df["review_id"].between(51, 70)][
    ["review_id", "manual_label"]
].to_string(index=False))
print("\nReview totals:")
print(df["manual_label"].value_counts().to_string())
