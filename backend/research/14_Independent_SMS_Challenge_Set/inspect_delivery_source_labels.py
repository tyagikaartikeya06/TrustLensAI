import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

files = [
    "ncsu_phishing_challenge_50_v1.csv",
    "ncsu_delivery_phishing_reviewed_candidates.csv",
    "ncsu_delivery_manual_review.csv",
]

for filename in files:
    df = pd.read_csv(folder + "\\" + filename, dtype=str).fillna("")
    print("\nFILE:", filename)
    print("Source-label distribution:")
    print(df["source_label"].value_counts(dropna=False).to_string())
    print("Blank source labels:", int((df["source_label"].str.strip() == "").sum()))
