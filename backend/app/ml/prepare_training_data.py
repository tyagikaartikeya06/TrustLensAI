
import pandas as pd
from urllib.parse import urlsplit
from pathlib import Path

DATASET_PATH = (
    Path(__file__).resolve().parent
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

df = pd.read_csv(DATASET_PATH, keep_default_na=False)

def extract_hostname(url):
    try:
        parsed = urlsplit(
            url if "://" in url else "http://" + url
        )
        return (parsed.hostname or "").lower()
    except ValueError:
        return ""

df["hostname"] = df["URL"].apply(extract_hostname)

print("Total records:", len(df))
print("Unique hostnames:", df["hostname"].nunique())
print("Empty hostnames:", (df["hostname"] == "").sum())

print("\nTop 15 most frequent hostnames:")
print(df["hostname"].value_counts().head(15))

print("\nLabel distribution by hostname:")
print(
    df.groupby("hostname")["label"]
      .nunique()
      .value_counts()
      .sort_index()
)

# Inspect hostnames that contain both phishing and legitimate URLs

hostname_stats = (
    df.groupby("hostname")
      .agg(
          total_urls=("URL", "count"),
          unique_labels=("label", "nunique"),
          phishing_urls=("label", lambda x: (x == 0).sum()),
          legitimate_urls=("label", lambda x: (x == 1).sum())
      )
      .reset_index()
)

mixed_hostnames = hostname_stats[
    hostname_stats["unique_labels"] > 1
].sort_values("total_urls", ascending=False)

print("\nMIXED-LABEL HOSTNAME ANALYSIS")
print("=" * 55)

print("Mixed-label hostnames:", len(mixed_hostnames))
print("URLs belonging to mixed-label hostnames:",
      mixed_hostnames["total_urls"].sum())

print("\nLargest mixed-label hostnames:")
print(mixed_hostnames.head(20).to_string(index=False))

print("\nHOSTNAME GROUP SIZE DISTRIBUTION")
print(hostname_stats["total_urls"].describe())
