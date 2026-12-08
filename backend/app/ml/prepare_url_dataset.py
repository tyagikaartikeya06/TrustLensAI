
import pandas as pd
from pathlib import Path
from feature_extraction.url_features import URLFeatureExtractor

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

OUTPUT_PATH = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

print("Loading original dataset...")

df = pd.read_csv(DATA_PATH, usecols=["URL", "label"])

print("Original records:", len(df))

# Remove missing values and duplicate URLs
df = df.dropna(subset=["URL", "label"]).copy()

df["URL"] = df["URL"].astype(str).str.strip()

df = df[df["URL"] != ""]

df = df.drop_duplicates(subset=["URL"]).copy()

print("Records after URL deduplication:", len(df))

extractor = URLFeatureExtractor()

feature_records = []
failed_records = []

print("\nExtracting URL features...")

for index, row in df.iterrows():

    try:
        features = extractor.extract_features(row["URL"])

        record = {
            "URL": row["URL"],
            **features,
            "label": int(row["label"])
        }

        feature_records.append(record)

    except (ValueError, TypeError) as error:

        failed_records.append({
            "URL": row["URL"],
            "error": str(error)
        })

result_df = pd.DataFrame(feature_records)

result_df.to_csv(OUTPUT_PATH, index=False)

print("\nDATASET GENERATION COMPLETE")
print("Successful records:", len(result_df))
print("Failed records:", len(failed_records))
print("Output:", OUTPUT_PATH)

print("\nLABEL DISTRIBUTION:")
print(result_df["label"].value_counts())

print("\nFEATURE DATASET SHAPE:")
print(result_df.shape)

if failed_records:
    failed_df = pd.DataFrame(failed_records)
    failed_df.to_csv(
        OUTPUT_PATH.parent / "failed_url_records.csv",
        index=False
    )

print("\nPROCESS FINISHED")
