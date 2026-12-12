import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

files = [
    "ncsu_phishing_challenge_50_v1.csv",
    "ncsu_phishing_exact_deduplicated_v1.csv",
    "ncsu_consolidated_phishing_candidates_v1.csv",
]

for filename in files:
    path = folder + "\\" + filename
    print("\n" + "=" * 70)
    print("FILE:", filename)

    try:
        df = pd.read_csv(path, dtype=str).fillna("")
        print("Rows:", len(df))
        print("Columns:", df.columns.tolist())

        for col in df.columns:
            if any(word in col.lower() for word in [
                "id", "message", "source", "label"
            ]):
                print("\n", col)
                print(df[col].head(3).to_string(index=False))
    except Exception as e:
        print("ERROR:", e)
