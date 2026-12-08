
import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

print("Loading TRUSTLENS AI dataset...")

df = pd.read_csv(DATA_PATH,keep_default_na=False)
print("Empty TLD values:", (df["TLD"] == "").sum())

print(
    "Empty TLD values for non-IP domains:",
    (
        (df["TLD"] == "") &
        (df["IsDomainIP"] == 0)
    ).sum()
)
print("\n1. DATASET OVERVIEW")
print("=" * 55)
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())

print("\n2. MISSING VALUES")
print("=" * 55)
print(df.isnull().sum().to_string())
print("Total missing:", df.isnull().sum().sum())

print("\n3. DUPLICATE RECORDS")
print("=" * 55)
print("Duplicate rows:", df.duplicated().sum())
print("Duplicate URLs:", df["URL"].duplicated().sum())

print("\n4. LABEL DISTRIBUTION")
print("=" * 55)
print(df["label"].value_counts().to_string())
print("\nLabel percentages:")
print((df["label"].value_counts(normalize=True) * 100).round(2))

print("\n5. DATA TYPES")
print("=" * 55)
print(df.dtypes.to_string())

print("\n6. NUMERICAL FEATURE VALIDATION")
print("=" * 55)

numeric_df = df.select_dtypes(include=np.number)

print("Infinite values:")
print(np.isinf(numeric_df).sum().to_string())

print("\nConstant numerical features:")
constant_features = [
    col for col in numeric_df.columns
    if df[col].nunique(dropna=False) <= 1
]
print(constant_features)

print("\n7. FEATURE CORRELATION WITH LABEL")
print("=" * 55)

correlations = (
    numeric_df.corr()["label"]
    .drop("label")
    .sort_values(key=abs, ascending=False)
)

print(correlations.round(4).to_string())

print("\n8. FEATURE SUMMARY")
print("=" * 55)
print(numeric_df.describe().round(3).to_string())

print("\nVALIDATION INSPECTION COMPLETED")
