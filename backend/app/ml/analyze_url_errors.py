
from pathlib import Path
from urllib.parse import urlsplit

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score
)
from sklearn.model_selection import GroupShuffleSplit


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

OUTPUT_DIR = BASE_DIR / "research" / "10_URL_Error_Analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Reproduce the original hostname-grouped split
# --------------------------------------------------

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

X = df.drop(
    columns=["URL", "hostname", "label", "TLD"]
)

y = df["label"]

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

test_records = df.iloc[test_idx].copy()


# --------------------------------------------------
# Verify hostname separation
# --------------------------------------------------

train_hosts = set(df.iloc[train_idx]["hostname"])
test_hosts = set(test_records["hostname"])

overlap = train_hosts & test_hosts

print("Hostname overlap:", len(overlap))

if overlap:
    raise ValueError(
        "Hostname leakage detected. Evaluation stopped."
    )


# --------------------------------------------------
# Load the trained model
# --------------------------------------------------

model = joblib.load(MODEL_PATH)

MODEL_FEATURES = list(model.feature_names_in_)

X_test = X_test[MODEL_FEATURES]

predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)

phishing_index = list(model.classes_).index(0)

phishing_probabilities = probabilities[:, phishing_index]


# --------------------------------------------------
# Evaluation metrics
# --------------------------------------------------

print("\n" + "=" * 60)
print("HOSTNAME-GROUPED URL MODEL EVALUATION")
print("=" * 60)

print("Test records:", len(y_test))
print("Phishing records:", (y_test == 0).sum())
print("Legitimate records:", (y_test == 1).sum())

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions, labels=[0, 1]))

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["Phishing", "Legitimate"],
        zero_division=0
    )
)

metrics = {
    "accuracy": accuracy_score(y_test, predictions),
    "phishing_precision": precision_score(
        y_test, predictions, pos_label=0, zero_division=0
    ),
    "phishing_recall": recall_score(
        y_test, predictions, pos_label=0, zero_division=0
    ),
    "phishing_f1": f1_score(
        y_test, predictions, pos_label=0, zero_division=0
    ),
    "roc_auc": roc_auc_score(
        (y_test == 0).astype(int),
        phishing_probabilities
    ),
    "pr_auc": average_precision_score(
        (y_test == 0).astype(int),
        phishing_probabilities
    )
}

print("\nMetrics:")
for name, value in metrics.items():
    print(f"{name}: {value:.6f}")


# --------------------------------------------------
# Identify misclassified records
# --------------------------------------------------

results = test_records[
    ["URL", "hostname", "label"]
].copy()

# Include all 18 features used by the model.
for feature in MODEL_FEATURES:
    results[feature] = X_test[feature].values

results["predicted_label"] = predictions
results["phishing_probability"] = phishing_probabilities

results["actual_label_name"] = results["label"].map({
    0: "phishing",
    1: "legitimate"
})

results["predicted_label_name"] = results[
    "predicted_label"
].map({
    0: "phishing",
    1: "legitimate"
})

results["error_type"] = "correct"

# Legitimate URLs incorrectly classified as phishing.
results.loc[
    (results["label"] == 1) &
    (results["predicted_label"] == 0),
    "error_type"
] = "false_positive"

# Phishing URLs incorrectly classified as legitimate.
results.loc[
    (results["label"] == 0) &
    (results["predicted_label"] == 1),
    "error_type"
] = "false_negative"


false_positives = results[
    results["error_type"] == "false_positive"
].copy()

false_negatives = results[
    results["error_type"] == "false_negative"
].copy()


# --------------------------------------------------
# Experiment 11: Feature-level error analysis
# --------------------------------------------------

feature_columns = MODEL_FEATURES

# Compare feature distributions across prediction groups.
feature_profiles = results.groupby(
    "error_type"
)[feature_columns].agg(["mean", "median"])

feature_profiles.to_csv(
    OUTPUT_DIR / "feature_profiles_by_error_type.csv"
)

# Compare false positives with correctly classified
# legitimate URLs.
legitimate_comparison = results[
    results["label"] == 1
].groupby("error_type")[feature_columns].mean()

legitimate_comparison.to_csv(
    OUTPUT_DIR / "legitimate_feature_comparison.csv"
)

# Compare false negatives with correctly classified
# phishing URLs.
phishing_comparison = results[
    results["label"] == 0
].groupby("error_type")[feature_columns].mean()

phishing_comparison.to_csv(
    OUTPUT_DIR / "phishing_feature_comparison.csv"
)

print("\nFEATURE PROFILES BY ERROR TYPE")
print(feature_profiles.to_string())

print("\nLEGITIMATE URL FEATURE COMPARISON")
print(legitimate_comparison.to_string())

print("\nPHISHING URL FEATURE COMPARISON")
print(phishing_comparison.to_string())



# --------------------------------------------------
# Save reports
# --------------------------------------------------

results.to_csv(
    OUTPUT_DIR / "all_test_predictions.csv",
    index=False
)

false_positives.to_csv(
    OUTPUT_DIR / "false_positives.csv",
    index=False
)

false_negatives.to_csv(
    OUTPUT_DIR / "false_negatives.csv",
    index=False
)

pd.DataFrame([metrics]).to_csv(
    OUTPUT_DIR / "evaluation_metrics.csv",
    index=False
)


print("\n" + "=" * 60)
print("ERROR ANALYSIS SUMMARY")
print("=" * 60)

print("False positives:", len(false_positives))
print("False negatives:", len(false_negatives))


print("\nHighest-confidence false positives:")
print(
    false_positives.sort_values(
        "phishing_probability",
        ascending=False
    )[
        ["URL", "phishing_probability"]
    ].head(10).to_string(index=False)
)

print("\nMost confident false negatives:")
print(
    false_negatives.sort_values(
        "phishing_probability",
        ascending=True
    )[
        ["URL", "phishing_probability"]
    ].head(10).to_string(index=False)
)


print("\nTop false negatives:")
print(
    false_negatives[
        ["URL", "phishing_probability"]
    ].head(10).to_string(index=False)
)

print("\nReports saved to:")
print(OUTPUT_DIR)
