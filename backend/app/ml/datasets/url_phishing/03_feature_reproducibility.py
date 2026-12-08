
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(
    BASE_DIR / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = df.drop_duplicates(subset="URL").copy()

# Features requiring investigation
features = [
    "URLSimilarityIndex",
    "TLDLegitimateProb",
    "URLCharProb",
    "CharContinuationRate"
]

print("\nFEATURE REPRODUCIBILITY AUDIT")
print("=" * 60)

for feature in features:

    print(f"\nFeature: {feature}")

    print("Data type:", df[feature].dtype)
    print("Unique values:", df[feature].nunique())
    print("Minimum:", df[feature].min())
    print("Maximum:", df[feature].max())
    print("Mean:", round(df[feature].mean(), 5))
    print("Standard deviation:",
          round(df[feature].std(), 5))

    print("\nSample values:")
    print(df[feature].head(5).tolist())

print("\nCORRELATION WITH TARGET")

print(
    df[features + ["label"]]
    .corr(numeric_only=True)["label"]
    .sort_values(ascending=False)
)

print("\nAUDIT COMPLETED")
