
import re
import pandas as pd
from pathlib import Path
from urllib.parse import urlparse

CURRENT_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    CURRENT_DIR.parent
    / "datasets"
    / "url_phishing"
    / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = pd.read_csv(DATASET_PATH)

url = "http://www.s107008.hostde20.fornex.host"

row = df[df["URL"] == url].iloc[0]

parsed = urlparse(url)
domain = parsed.hostname or ""

normalized_domain = re.sub(
    r"^www\.",
    "",
    domain,
    flags=re.IGNORECASE
)

print("\nORIGINAL DATASET VALUES")
print("=" * 50)

for feature in [
    "URLLength",
    "DomainLength",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL"
]:
    print(f"{feature}: {row[feature]}")

print("\nNORMALIZATION INVESTIGATION")
print("=" * 50)

for name, value in [
    ("Full URL", url),
    ("Domain", domain),
    ("Normalized domain", normalized_domain)
]:
    print(f"\n{name}:")
    print("Value:", value)
    print("Length:", len(value))
    print("Letters:", sum(c.isalpha() for c in value))
    print("Digits:", sum(c.isdigit() for c in value))
    print("Non-alphanumeric:",
          sum(not c.isalnum() for c in value))
    print("Periods:", value.count("."))

print("\nINVESTIGATION COMPLETED")
