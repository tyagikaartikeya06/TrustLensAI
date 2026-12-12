import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
source = folder + r"\nus_legitimate_manual_review_v1.csv"

df = pd.read_csv(source)
accepted = df[df["manual_label"] == "legitimate"].sort_values("review_id")

if len(accepted) < 50:
    raise ValueError(f"Only {len(accepted)} legitimate records available.")

selected = accepted.head(50).copy()
selected.insert(0, "challenge_record_id", range(1, 51))
selected["challenge_label"] = "legitimate"

out = folder + r"\nus_legitimate_challenge_50_draft_v1.csv"
selected.to_csv(out, index=False, encoding="utf-8-sig")

print("Selected legitimate records:", len(selected))
print("Unique NUS row IDs:", selected["nus_row_id"].nunique())
print("Unique source IDs:", selected["source_record_id"].nunique())
print("Label distribution:")
print(selected["challenge_label"].value_counts().to_string())
print("Saved:", out)
print("\nSelected review IDs:")
print(selected["review_id"].tolist())
