import pandas as pd

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

files = [
    "ncsu_credential_shortlist_v1.csv",
    "ncsu_manual_labeling_sheet.csv",
    "ncsu_credential_template_inventory.csv",
]

for filename in files:
    print("\n" + "=" * 70)
    print("FILE:", filename)

    df = pd.read_csv(folder + "\\" + filename, dtype=str).fillna("")
    print("Rows:", len(df))
    print("Columns:", df.columns.tolist())

    if "source_message_id" in df.columns:
        ids = ["40700", "59893", "26647", "54872", "52162",
               "16435", "44603", "32937", "54270", "36947"]

        found = df[df["source_message_id"].isin(ids)]
        print("\nSelected credential IDs found:", len(found))
        print(found.to_string(index=False))
