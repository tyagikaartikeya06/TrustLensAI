
from pathlib import Path
from urllib.parse import urlsplit

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score,
    average_precision_score
)


# --------------------------------------------------
# Paths and configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "research"
    / "13_URL_Validation_Threshold_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

THRESHOLDS = [0.30, 0.40, 0.50, 0.60, 0.70]


# --------------------------------------------------
# Load and prepare dataset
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

groups = df["hostname"]


# --------------------------------------------------
# Outer hostname-grouped split
# Reproduce the original 80:20 split.
# The outer test portion is NOT used here.
# --------------------------------------------------

outer_splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

outer_train_idx, outer_test_idx = next(
    outer_splitter.split(X, y, groups=groups)
)

X_outer_train = X.iloc[outer_train_idx]
y_outer_train = y.iloc[outer_train_idx]

outer_train_groups = groups.iloc[outer_train_idx]


# --------------------------------------------------
# Inner hostname-grouped training/validation split
# 80% training and 20% validation within outer train.
# --------------------------------------------------

inner_splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

inner_train_relative, val_relative = next(
    inner_splitter.split(
        X_outer_train,
        y_outer_train,
        groups=outer_train_groups
    )
)

# Convert relative indices to original dataset indices.
train_idx = outer_train_idx[inner_train_relative]
val_idx = outer_train_idx[val_relative]

X_train = X.iloc[train_idx]
y_train = y.iloc[train_idx]

X_val = X.iloc[val_idx]
y_val = y.iloc[val_idx]


# --------------------------------------------------
# Verify hostname separation
# --------------------------------------------------

train_hosts = set(groups.iloc[train_idx])
val_hosts = set(groups.iloc[val_idx])

test_hosts = set(groups.iloc[outer_test_idx])

train_val_overlap = train_hosts & val_hosts
train_test_overlap = train_hosts & test_hosts
val_test_overlap = val_hosts & test_hosts

print("\nHOSTNAME SEPARATION")
print("Training hostnames:", len(train_hosts))
print("Validation hostnames:", len(val_hosts))
print("Outer test hostnames:", len(test_hosts))

print("Train-validation overlap:", len(train_val_overlap))
print("Train-test overlap:", len(train_test_overlap))
print("Validation-test overlap:", len(val_test_overlap))

if train_val_overlap or train_test_overlap or val_test_overlap:
    raise ValueError("Hostname overlap detected. Experiment stopped.")


# --------------------------------------------------
# Train Random Forest on inner training data only
# --------------------------------------------------

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Phishing is class 0.
phishing_index = list(model.classes_).index(0)

probabilities = model.predict_proba(X_val)

phishing_probabilities = probabilities[:, phishing_index]

# Convert labels:
# Original 0 = phishing -> positive class 1
# Original 1 = legitimate -> negative class 0

y_val_binary = (y_val == 0).astype(int)


# --------------------------------------------------
# Threshold evaluation on validation data
# --------------------------------------------------

results = []

print("\n" + "=" * 75)
print("VALIDATION-BASED URL THRESHOLD ANALYSIS")
print("=" * 75)

print("Training records:", len(X_train))
print("Validation records:", len(X_val))
print("Validation phishing:", int((y_val == 0).sum()))
print("Validation legitimate:", int((y_val == 1).sum()))

print(
    "Validation ROC-AUC:",
    round(
        roc_auc_score(
            y_val_binary,
            phishing_probabilities
        ),
        6
    )
)

print(
    "Validation PR-AUC:",
    round(
        average_precision_score(
            y_val_binary,
            phishing_probabilities
        ),
        6
    )
)

for threshold in THRESHOLDS:

    y_pred = (
        phishing_probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_val_binary,
        y_pred,
        labels=[0, 1]
    ).ravel()

    results.append({
        "threshold": threshold,
        "accuracy": accuracy_score(y_val_binary, y_pred),
        "phishing_precision": precision_score(
            y_val_binary,
            y_pred,
            zero_division=0
        ),
        "phishing_recall": recall_score(
            y_val_binary,
            y_pred,
            zero_division=0
        ),
        "phishing_f1": f1_score(
            y_val_binary,
            y_pred,
            zero_division=0
        ),
        "true_positives": tp,
        "false_positives": fp,
        "true_negatives": tn,
        "false_negatives": fn
    })


# --------------------------------------------------
# Save validation results
# --------------------------------------------------

results_df = pd.DataFrame(results)

results_df.to_csv(
    OUTPUT_DIR / "validation_threshold_comparison.csv",
    index=False
)

validation_predictions = pd.DataFrame({
    "URL": df.iloc[val_idx]["URL"].values,
    "hostname": groups.iloc[val_idx].values,
    "actual_label": y_val.values,
    "phishing_probability": phishing_probabilities
})

validation_predictions.to_csv(
    OUTPUT_DIR / "validation_predictions.csv",
    index=False
)


# --------------------------------------------------
# Display results
# --------------------------------------------------

print("\nVALIDATION THRESHOLD COMPARISON")

print(
    results_df.round(6).to_string(index=False)
)

print("\nResults saved to:")
print(OUTPUT_DIR)

print("\nExperiment 13 completed.")
print(
    "No threshold was automatically selected. "
    "Review the validation trade-offs before deciding."
)
