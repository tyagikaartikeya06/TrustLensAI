import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

selected = pd.read_csv(
    folder + r"\ncsu_phishing_challenge_50_v1.csv",
    dtype=str
).fillna("")

files = [
    "ncsu_banking_manual_review.csv",
    "ncsu_delivery_manual_review.csv",
    "ncsu_credential_template_inventory.csv",
]

inventory = pd.concat(
    [pd.read_csv(folder + "\\" + f, dtype=str).fillna("") for f in files],
    ignore_index=True
)

results = []

for _, row in selected.iterrows():
    matches = inventory[
        inventory["source_message_id"] == row["source_message_id"]
    ]

    if len(matches) == 0:
        status = "NOT_FOUND"
    else:
        match = matches.iloc[0]
        text_match = match["message_text"] == row["message_text"]
        label_match = match["manual_label"] == row["manual_label"]
        status = (
            "MATCH" if text_match and label_match
            else "TEXT_OR_LABEL_DIFFERENCE"
        )

    results.append({
        "source_message_id": row["source_message_id"],
        "source_inventory": row["source_inventory"],
        "status": status
    })

audit = pd.DataFrame(results)

print("TOTAL SELECTED:", len(audit))
print("\nMATCH STATUS:")
print(audit["status"].value_counts().to_string())

print("\nNON-MATCHING RECORDS:")
print(audit[audit["status"] != "MATCH"].to_string(index=False))

audit.to_csv(
    folder + r"\ncsu_source_provenance_audit_v1.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nAudit saved: ncsu_source_provenance_audit_v1.csv")
