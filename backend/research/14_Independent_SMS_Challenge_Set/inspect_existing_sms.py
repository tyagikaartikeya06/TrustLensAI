import pandas as pd

files = {
    "UCI": r"C:\TrustLensAI\backend\app\ml\datasets\uci_sms\uci_sms_clean.csv",
    "Custom_1": r"C:\TrustLensAI\backend\app\ml\datasets\messages.csv",
    "Custom_2": r"C:\TrustLensAI\backend\app\ml\datasets\messages_v2.csv"
}

for name, path in files.items():
    df = pd.read_csv(path)
    print(f"\n--- {name} ---")
    print("Rows:", len(df))
    print("Columns:", list(df.columns))
    print("Data types:", df.dtypes.astype(str).to_dict())
    print("Label distribution:")
    print(df.iloc[:, -1].value_counts(dropna=False).to_dict())
