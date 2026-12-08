
import pandas as pd
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    BASE_DIR.parent
    / "datasets"
    / "url_phishing"
    / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = pd.read_csv(DATA_PATH)

sample = df.sample(15, random_state=42)

def count_features(value):
    return {
        "length": len(value),
        "letters": sum(c.isalpha() for c in value),
        "digits": sum(c.isdigit() for c in value),
        "all_special": sum(not c.isalnum() for c in value),
        "selected_special": sum(
            value.count(c)
            for c in ["@", "-", "_", ".", "/", "#", "%", "+"]
        )
    }

print("\nDATASET FEATURE DIAGNOSTICS")
print("=" * 80)

for index, row in sample.iterrows():

    url = str(row["URL"])

    parsed = urlparse(
        url if "://" in url else "http://" + url
    )

    domain = parsed.hostname or ""

    variants = {
        "full_url": url,
        "without_scheme": (
            url.split("://", 1)[-1]
            if "://" in url else url
        ),
        "domain": domain,
        "domain_without_www": (
            domain[4:]
            if domain.lower().startswith("www.")
            else domain
        )
    }

    print("\n" + "-" * 80)
    print("DATASET INDEX:", index)
    print("URL:", url)

    print("\nDATASET VALUES:")
    print("URLLength:", row["URLLength"])
    print("Letters:", row["NoOfLettersInURL"])
    print("Digits:", row["NoOfDegitsInURL"])
    print("Other special:", row["NoOfOtherSpecialCharsInURL"])

    print("\nCALCULATED VALUES:")

    for name, value in variants.items():
        print(name, ":", count_features(value))

print("\nDIAGNOSTIC COMPLETED")

# -------------------------------------------------
# LARGE-SAMPLE FEATURE MATCH ANALYSIS
# -------------------------------------------------

sample_large = df.sample(
    n=min(1000, len(df)),
    random_state=42
)

metrics = {
    "URLLength": [],
    "NoOfLettersInURL": [],
    "NoOfDegitsInURL": [],
    "NoOfOtherSpecialCharsInURL": []
}

for _, row in sample_large.iterrows():

    url = str(row["URL"])

    # Count directly from the original URL
    calculated = {
        "URLLength": len(url),
        "NoOfLettersInURL": sum(c.isalpha() for c in url),
        "NoOfDegitsInURL": sum(c.isdigit() for c in url),
        "NoOfOtherSpecialCharsInURL": sum(
            url.count(c)
            for c in ["@", "-", "_", ".", "/", "#", "%", "+"]
        )
    }

    for feature, value in calculated.items():
        metrics[feature].append(
            value == row[feature]
        )

print("\nLARGE SAMPLE VALIDATION (1000 URLs)")
print("=" * 60)

for feature, matches in metrics.items():

    match_percentage = (
        sum(matches) / len(matches)
    ) * 100

    print(
        f"{feature}: {match_percentage:.2f}%"
    )
