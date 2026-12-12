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
    "ncsu_delivery_phishing_reviewed_candidates.csv",
]

inventory = pd.concat(
    [pd.read_csv(folder + "\\" + f, dtype=str).fillna("")
     for f in files],
    ignore_index=True
)

for _, s in selected.iterrows():
    matches = inventory[
        inventory["source_message_id"] == s["source_message_id"]
    ]

    labels = sorted(set(matches["manual_label"].tolist())) if len(matches) else []
    statuses = sorted(set(matches["review_status"].tolist())) if "review_status" in matches else []

    print(
        s["source_message_id"],
        "| inventory:", s["source_inventory"],
        "| selected:", s["manual_label"],
        "| inventory labels:", labels,
        "| statuses:", statuses
    )
