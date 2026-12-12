import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

draft_path = folder + r"\trustlens_sms_challenge_100_draft_v1.csv"
selected_path = folder + r"\ncsu_phishing_challenge_50_v1.csv"

df = pd.read_csv(draft_path, dtype=str).fillna("")
selected = pd.read_csv(selected_path, dtype=str).fillna("")

# Add explicit source message identifier and inventory fields
df["source_message_id"] = ""
df["source_inventory"] = ""

for _, row in selected.iterrows():
    mask = (
        (df["challenge_label"] == "phishing") &
        (df["source_record_id"] == row["source_message_id"])
    )

    if mask.sum() != 1:
        raise ValueError(
            f"Expected one match for source ID {row['source_message_id']}; "
            f"found {mask.sum()}"
        )

    df.loc[mask, "source_message_id"] = row["source_message_id"]
    df.loc[mask, "source_inventory"] = row["source_inventory"]
    df.loc[mask, "source_label"] = row["source_label"]
    df.loc[mask, "manual_label"] = row["manual_label"]

# NUS records: preserve their existing source record and row identifiers
nus = df["challenge_label"] == "legitimate"
df.loc[nus, "source_inventory"] = "NUS_SMS_Corpus"

preview_path = folder + r"\trustlens_sms_challenge_100_provenance_preview_v1.csv"
df.to_csv(preview_path, index=False, encoding="utf-8-sig")

print("PREVIEW CREATED:", preview_path)
print("Total records:", len(df))
print("\nSource inventory:")
print(df["source_inventory"].value_counts().to_string())
print("\nPhishing source IDs populated:",
      int((df.loc[~nus, "source_message_id"] != "").sum()))
print("NUS source row IDs retained:",
      int((df.loc[nus, "source_row_id"] != "").sum()))
print("Missing NCSU source labels:",
      int((df.loc[~nus, "source_label"] == "").sum()))
print("\nOriginal draft was not modified.")
