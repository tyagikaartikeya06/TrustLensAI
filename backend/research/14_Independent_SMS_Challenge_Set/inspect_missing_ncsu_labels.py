import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

draft = pd.read_csv(
    folder + r"\trustlens_sms_challenge_100_draft_v1.csv",
    dtype=str
).fillna("")

source = pd.read_csv(
    folder + r"\ncsu_phishing_messages.csv",
    dtype=str
).fillna("")

print("ORIGINAL NCSU COLUMNS:")
print(source.columns.tolist())

missing = draft[
    (draft["source_dataset"] == "NCSU SMS Phishing Dataset") &
    (draft["source_label"].str.strip() == "")
]

print("\nNCSU RECORDS WITH MISSING SOURCE LABEL:", len(missing))

for _, row in missing.iterrows():
    sid = row["source_record_id"]
    match = source[source["messageID"].astype(str) == sid]

    print("\nSource ID:", sid)
    print("Matching original rows:", len(match))

    if not match.empty:
        print(match[["messageID", "message"]].head(2).to_string(index=False))
