
from pathlib import Path
from urllib.parse import urlsplit

import joblib
import pandas as pd

from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


# --------------------------------------------------
# Paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "random_forest_hostname_grouped.pkl"
)

OUTPUT_DIR = BASE_DIR / "research" / "12_URL_Threshold_Analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Load dataset
# --------------------------------------------------

df = pd.read_csv(
    DATASET_PATH,
    keep_default_na=False
)


def extract_hostname(url):
    try:
        parsed = urlsplit(
            url if "://" in url else "http://" + url
        )
        return (parsed.hostname or "").lower()
    except ValueError:
        return ""


df["hostname"] = df["URL"].apply(extract_hostname)

X = df.drop(
    columns=["URL", "hostname", "label", "TLD"]
)

y = df["label"].astype(int)


# --------------------------------------------------
# Reproduce original hostname-grouped split
# --------------------------------------------------

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(X, y, groups=df["hostname"])
)

X_test = X.iloc[test_idx]
y_test = y.iloc[test_idx]


train_hosts = set(df.iloc[train_idx]["hostname"])
test_hosts = set(df.iloc[test_idx]["hostname"])

if train_hosts & test_hosts:
    raise ValueError("Hostname overlap detected.")


# --------------------------------------------------
# Load trained model
# --------------------------------------------------

model = joblib.load(MODEL_PATH)

MODEL_FEATURES = list(model.feature_names_in_)

X_test = X_test[MODEL_FEATURES]

probabilities = model.predict_proba(X_test)

phishing_index = list(model.classes_).index(0)

phishing_probabilities = probabilities[:, phishing_index]

# Convert original labels:
# 0 = phishing -> 1 (positive)
# 1 = legitimate -> 0 (negative)

y_true = (y_test == 0).astype(int)


# --------------------------------------------------
# Evaluate different thresholds
# --------------------------------------------------

thresholds = [0.30, 0.40, 0.50, 0.60, 0.70]

results = []

print("\n" + "=" * 75)
print("URL PHISHING CLASSIFICATION THRESHOLD ANALYSIS")
print("=" * 75)

print("Test records:", len(y_test))
print("Hostname overlap:", len(train_hosts & test_hosts))

for threshold in thresholds:

    # Predict phishing when probability reaches threshold.
    y_pred = (
        phishing_probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1]
    ).ravel()

    accuracy = accuracy_score(y_true, y_pred)

    precision = precision_score(
        y_true,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_true,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_true,
        y_pred,
        zero_division=0
    )

    results.append({
        "threshold": threshold,
        "accuracy": accuracy,
        "phishing_precision": precision,
        "phishing_recall": recall,
        "phishing_f1": f1,
        "true_positives": tp,
        "false_positives": fp,
        "true_negatives": tn,
        "false_negatives": fn
    })


# --------------------------------------------------
# Display results
# --------------------------------------------------

results_df = pd.DataFrame(results)

print("\nTHRESHOLD COMPARISON")
print(
    results_df.round(6).to_string(index=False)
)


# --------------------------------------------------
# Save results
# --------------------------------------------------

results_df.to_csv(
    OUTPUT_DIR / "threshold_comparison.csv",
    index=False
)

print("\nResults saved to:")
print(OUTPUT_DIR)

print("\nExperiment completed.")
