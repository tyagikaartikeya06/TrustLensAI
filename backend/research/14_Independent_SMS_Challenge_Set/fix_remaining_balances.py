import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\trustlens_sms_challenge_100_draft_v1.csv"
df = pd.read_csv(p)

replacements = {
    52162: "3,975,720[.]88",
    54270: "3,883,257[.]57"
}

for source_id, value in replacements.items():
    mask = (
        (df["challenge_label"] == "phishing") &
        (df["source_record_id"].astype(str) == str(source_id))
    )
    df.loc[mask, "message_text"] = df.loc[mask, "message_text"].str.replace(
        value, "[REDACTED]", regex=False
    )

df.to_csv(p, index=False, encoding="utf-8-sig")

for source_id in replacements:
    row = df[df["source_record_id"].astype(str) == str(source_id)]
    print(source_id, "|", row.iloc[0]["message_text"])

print("\nUpdated publication draft:", len(df), "records")
