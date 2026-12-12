import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

selected = pd.read_csv(
    folder + r"\ncsu_phishing_challenge_50_v1.csv",
    dtype=str
).fillna("")

sources = {
    "banking": "ncsu_banking_manual_review.csv",
    "delivery": "ncsu_delivery_phishing_reviewed_candidates.csv",
    "credential": "ncsu_manual_labeling_sheet.csv",
}

results = []

for category, filename in sources.items():
    source = pd.read_csv(
        folder + "\\" + filename,
        dtype=str
    ).fillna("")

    subset = selected[selected["source_inventory"] == category]

    for _, row in subset.iterrows():
        matches = source[
            source["source_message_id"] == row["source_message_id"]
        ]

        if matches.empty:
            status = "NOT_FOUND"
        else:
            valid = matches[
                (matches["manual_label"] == row["manual_label"]) &
                (matches["message_text"] == row["message_text"])
            ]
            status = "MATCH" if not valid.empty else "DIFFERENCE"

        results.append({
            "source_message_id": row["source_message_id"],
            "category": category,
            "status": status
        })

audit = pd.DataFrame(results)

print("TOTAL:", len(audit))
print("\nRESULTS:")
print(audit["status"].value_counts().to_string())
print("\nCATEGORY BREAKDOWN:")
print(pd.crosstab(audit["category"], audit["status"]).to_string())
print("\nEXCEPTIONS:")
print(audit[audit["status"] != "MATCH"].to_string(index=False))

audit.to_csv(
    folder + r"\ncsu_source_provenance_audit_v2.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSaved: ncsu_source_provenance_audit_v2.csv")
