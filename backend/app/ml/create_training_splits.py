
import pandas as pd
from pathlib import Path

from sklearn.model_selection import (
    train_test_split,
    GroupShuffleSplit
)

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

OUTPUT_DIR = BASE_DIR / "datasets" / "url_phishing" / "splits"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATASET_PATH, keep_default_na=False)

# Extract hostname
from urllib.parse import urlsplit

def extract_hostname(url):
    try:
        parsed = urlsplit(
            url if "://" in url else "http://" + url
        )
        return (parsed.hostname or "").lower()
    except ValueError:
        return ""

df["hostname"] = df["URL"].apply(extract_hostname)

# Separate features and labels
# URL and hostname are identifiers, not model features.
X = df.drop(columns=["URL", "hostname", "label", "TLD"])
y = df["label"]

# 1. Random stratified split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

random_train = X_train.copy()
random_train["label"] = y_train

random_test = X_test.copy()
random_test["label"] = y_test

random_train.to_csv(
    OUTPUT_DIR / "random_train.csv", index=False
)
random_test.to_csv(
    OUTPUT_DIR / "random_test.csv", index=False
)

# 2. Hostname-grouped split
group_split = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_idx, test_idx = next(
    group_split.split(X, y, groups=df["hostname"])
)

X_group_train = X.iloc[train_idx]
X_group_test = X.iloc[test_idx]

y_group_train = y.iloc[train_idx]
y_group_test = y.iloc[test_idx]

group_train = X_group_train.copy()
group_train["label"] = y_group_train

group_test = X_group_test.copy()
group_test["label"] = y_group_test

group_train.to_csv(
    OUTPUT_DIR / "hostname_train.csv", index=False
)
group_test.to_csv(
    OUTPUT_DIR / "hostname_test.csv", index=False
)

# Verify hostname overlap
train_hosts = set(df.iloc[train_idx]["hostname"])
test_hosts = set(df.iloc[test_idx]["hostname"])

print("\nRANDOM STRATIFIED SPLIT")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Training phishing:", (y_train == 0).sum())
print("Testing phishing:", (y_test == 0).sum())

print("\nHOSTNAME-GROUPED SPLIT")
print("Training records:", len(X_group_train))
print("Testing records:", len(X_group_test))
print("Training hostnames:", len(train_hosts))
print("Testing hostnames:", len(test_hosts))
print("Hostname overlap:", len(train_hosts & test_hosts))

print("\nGrouped training label distribution:")
print(y_group_train.value_counts())

print("\nGrouped testing label distribution:")
print(y_group_test.value_counts())

print("\nSPLIT FILES SAVED TO:")
print(OUTPUT_DIR)
