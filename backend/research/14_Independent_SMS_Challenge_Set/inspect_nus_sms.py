import pandas as pd

path = r"nus_sms_extracted_all_v1.csv"
df = pd.read_csv(path, encoding="utf-8-sig")

print("Total records:", len(df))
print("Empty messages:", df["message_text"].fillna("").str.strip().eq("").sum())
print("Exact duplicate messages:", df["message_text"].duplicated().sum())
print("Unique messages:", df["message_text"].nunique())
print("\nLanguage distribution:")
print(df["language"].value_counts(dropna=False).to_string())
print("\nCollection method distribution:")
print(df["collection_method"].value_counts(dropna=False).head(10).to_string())
print("\nMessage length statistics:")
print(df["message_text"].fillna("").str.len().describe().round(1).to_string())
