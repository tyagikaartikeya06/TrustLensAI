
import pandas as pd
from pathlib import Path

path = (
    Path(__file__).resolve().parent
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

df = pd.read_csv(path)

print("Missing TLD:", df["TLD"].isna().sum())

print("\nIP address counts:")
print(df["IsDomainIP"].value_counts(dropna=False))

print("\nIP addresses with missing TLD:")
print(
    df[
        df["TLD"].isna()
    ][
        ["URL", "IsDomainIP", "TLDLength", "NoOfSubDomain"]
    ].head(15).to_string(index=False)
)

print("\nMissing TLD with non-IP domain:")
print(
    df[
        df["TLD"].isna() & (df["IsDomainIP"] == 0)
    ].head(15).to_string(index=False)
)
