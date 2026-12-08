
import sys
from pathlib import Path

import pandas as pd

# Project paths
CURRENT_DIR = Path(__file__).resolve().parent
ML_DIR = CURRENT_DIR.parent
DATASET_DIR = ML_DIR / "datasets" / "url_phishing"

sys.path.insert(0, str(CURRENT_DIR))

from url_features import URLFeatureExtractor

df = pd.read_csv(
    DATASET_DIR / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = df.drop_duplicates(subset="URL")

extractor = URLFeatureExtractor()

# Compare a small sample first
sample = df.sample(
    n=20,
    random_state=42
)

features_to_compare = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL",
    "IsHTTPS"
]

results = []

for _, row in sample.iterrows():

    try:
        extracted = extractor.extract_features(row["URL"])

        for feature in features_to_compare:

            original = row[feature]
            calculated = extracted[feature]

            results.append({
                "URL": row["URL"],
                "Feature": feature,
                "Original": original,
                "Calculated": calculated,
                "Match": (
                    abs(float(original) - float(calculated))
                    < 1e-6
                )
            })

    except Exception as error:
        print("Error:", row["URL"], error)

results_df = pd.DataFrame(results)

print("\nFEATURE VALIDATION RESULTS")
print("=" * 60)

summary = results_df.groupby("Feature")["Match"].agg(
    ["sum", "count", "mean"]
)

summary.columns = [
    "Matches",
    "Total",
    "Accuracy"
]

print(summary.to_string())

print("\nTOTAL MATCHES:",
      results_df["Match"].sum())

print("TOTAL COMPARISONS:",
      len(results_df))

print("\nMISMATCH EXAMPLES:")

print(
    results_df[~results_df["Match"]]
    .head(20)
    .to_string(index=False)
)
