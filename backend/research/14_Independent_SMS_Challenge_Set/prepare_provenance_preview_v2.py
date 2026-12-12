import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

draft = pd.read_csv(folder + r"\trustlens_sms_challenge_100_draft_v1.csv", dtype=str).fillna("")
selected = pd.read_csv(folder + r"\ncsu_phishing_challenge_50_v1.csv", dtype=str).fillna("")

banking = pd.read_csv(folder + r"\ncsu_banking_manual_review.csv", dtype=str).fillna("")
delivery_source = pd.read_csv(folder + r"\ncsu_delivery_manual_review.csv", dtype=str).fillna("")
delivery_reviewed = pd.read_csv(folder + r"\ncsu_delivery_phishing_reviewed_candidates.csv", dtype=str).fillna("")
credential = pd.read_csv(folder + r"\ncsu_manual_labeling_sheet.csv", dtype=str).fillna("")

sources = {
    "banking": (banking, banking),
    "delivery": (delivery_source, delivery_reviewed),
    "credential": (credential, credential),
}

draft["source_message_id"] = ""
draft["source_inventory"] = ""

for _, row in selected.iterrows():
    sid = row["source_message_id"]
    category = row["source_inventory"]
    source_df, review_df = sources[category]

    source_match = source_df[source_df["source_message_id"] == sid]
    review_match = review_df[review_df["source_message_id"] == sid]

    if len(source_match) != 1 or len(review_match) < 1:
        raise ValueError(f"Unverified provenance for {category} ID {sid}")

    mask = (
        (draft["challenge_label"] == "phishing") &
        (draft["source_record_id"] == sid)
    )

    if mask.sum() != 1:
        raise ValueError(f"Expected one challenge record for {sid}")

    draft.loc[mask, "source_message_id"] = sid
    draft.loc[mask, "source_inventory"] = category
    draft.loc[mask, "source_label"] = source_match.iloc[0]["source_label"]
    draft.loc[mask, "manual_label"] = review_match.iloc[0]["manual_label"]

nus = draft["challenge_label"] == "legitimate"
draft.loc[nus, "source_inventory"] = "NUS_SMS_Corpus"

out = folder + r"\trustlens_sms_challenge_100_provenance_preview_v2.csv"
draft.to_csv(out, index=False, encoding="utf-8-sig")

print("Preview v2:", out)
print("\nSource labels:")
print(draft["source_label"].value_counts(dropna=False).to_string())
print("\nManual labels:")
print(draft["manual_label"].value_counts(dropna=False).to_string())
print("\nMissing NCSU source labels:",
      int((draft.loc[~nus, "source_label"].str.strip() == "").sum()))
print("Missing NCSU source IDs:",
      int((draft.loc[~nus, "source_message_id"].str.strip() == "").sum()))
print("NUS source row IDs retained:",
      int((draft.loc[nus, "source_row_id"].str.strip() != "").sum()))
print("\nOriginal draft unchanged.")
