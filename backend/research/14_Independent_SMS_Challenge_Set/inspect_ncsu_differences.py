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

for sid in ["3", "40700"]:
    print("\n" + "=" * 75)
    print("SOURCE MESSAGE ID:", sid)

    s = selected[selected["source_message_id"] == sid].iloc[0]
    print("\nSELECTED CHALLENGE RECORD:")
    print("Label:", repr(s["manual_label"]))
    print("Text:", s["message_text"])

    matches = inventory[inventory["source_message_id"] == sid]

    for _, m in matches.iterrows():
        print("\nINVENTORY RECORD:")
        print("Label:", repr(m.get("manual_label", "")))
        print("Status:", repr(m.get("review_status", "")))
        print("Text:", m["message_text"])
