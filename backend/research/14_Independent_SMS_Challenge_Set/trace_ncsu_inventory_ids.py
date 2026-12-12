import pandas as pd
import os

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

target = pd.read_csv(
    folder + r"\ncsu_phishing_challenge_50_v1.csv",
    dtype=str
).fillna("")

target_ids = set(target["source_message_id"])

files = [
    "ncsu_banking_manual_review.csv",
    "ncsu_delivery_manual_review.csv",
    "ncsu_delivery_phishing_reviewed_candidates.csv",
    "ncsu_credential_template_inventory.csv",
    "ncsu_delivery_template_inventory.csv",
    "ncsu_delivery_campaign_review_v2.csv",
]

for filename in files:
    path = os.path.join(folder, filename)

    if not os.path.exists(path):
        continue

    df = pd.read_csv(path, dtype=str).fillna("")
    print("\nFILE:", filename)
    print("Rows:", len(df))
    print("Columns:", df.columns.tolist())

    id_cols = [
        c for c in df.columns
        if "id" in c.lower() or "message" in c.lower()
    ]

    for col in id_cols:
        matches = df[df[col].isin(target_ids)]
        if len(matches):
            print(
                "Matching column:", col,
                "| Matched records:", len(matches)
            )
            print(matches.head(2).to_string(index=False))
