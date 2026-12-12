import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

selected = pd.read_csv(
    folder + r"\ncsu_phishing_challenge_50_v1.csv",
    dtype=str
).fillna("")

delivery = pd.read_csv(
    folder + r"\ncsu_delivery_manual_review.csv",
    dtype=str
).fillna("")

ids = selected.loc[
    selected["source_inventory"] == "delivery",
    "source_message_id"
]

matches = delivery[
    delivery["source_message_id"].isin(ids)
]

print("Selected delivery records:", len(ids))
print("Matched inventory records:", len(matches))
print("\nAvailable source labels:")
print(matches["source_label"].value_counts(dropna=False).to_string())

print("\nBlank source labels:",
      int((matches["source_label"].str.strip() == "").sum()))

print("\nReview statuses:")
print(matches["review_status"].value_counts(dropna=False).to_string())

print("\nSource IDs and labels:")
print(matches[["source_message_id", "source_label", "manual_label",
               "review_status"]].to_string(index=False))
