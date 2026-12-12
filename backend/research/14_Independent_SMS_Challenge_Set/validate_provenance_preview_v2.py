import pandas as pd

p = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set\trustlens_sms_challenge_100_provenance_preview_v2.csv"
df = pd.read_csv(p, dtype=str).fillna("")

print("Rows:", len(df))
print("Unique challenge IDs:", df["challenge_record_id"].nunique())
print("Unique messages:", df["message_text"].nunique())
print("Missing messages:", int((df["message_text"].str.strip() == "").sum()))
print("Missing manual labels:", int((df["manual_label"].str.strip() == "").sum()))
print("Missing source datasets:", int((df["source_dataset"].str.strip() == "").sum()))
print("Missing source IDs:", int((df["source_record_id"].str.strip() == "").sum()))
print("Missing source message IDs for NCSU:",
      int((df.loc[df["challenge_label"] == "phishing", "source_message_id"].str.strip() == "").sum()))

print("\nChallenge labels:")
print(df["challenge_label"].value_counts().to_string())

print("\nSource inventory:")
print(df["source_inventory"].value_counts().to_string())

print("\nDuplicate challenge IDs:",
      int(df["challenge_record_id"].duplicated().sum()))
