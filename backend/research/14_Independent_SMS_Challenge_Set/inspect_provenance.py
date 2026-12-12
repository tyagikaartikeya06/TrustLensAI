import pandas as pd

p = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set\trustlens_sms_challenge_100_draft_v1.csv"
df = pd.read_csv(p, dtype=str).fillna("")

print("COLUMNS:")
print(df.columns.tolist())

print("\nMISSING VALUES BY IMPORTANT FIELD:")
for col in ["source_dataset", "source_record_id", "source_row_id",
            "source_label", "manual_label"]:
    if col in df.columns:
        print(col, ":", int((df[col].str.strip() == "").sum()))

print("\nRECORD 83:")
print(df[df["challenge_record_id"] == "83"].to_string(index=False))

print("\nNUS SAMPLE:")
print(df[df["source_dataset"].str.contains("NUS", case=False)][
    ["challenge_record_id", "source_record_id", "source_row_id",
     "source_label", "manual_label"]
].head(5).to_string(index=False))

print("\nNCSU SAMPLE:")
print(df[df["source_dataset"].str.contains("NCSU", case=False)][
    ["challenge_record_id", "source_record_id", "source_row_id",
     "source_label", "manual_label"]
].head(5).to_string(index=False))
