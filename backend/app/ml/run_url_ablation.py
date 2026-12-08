
import pandas as pd
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score
)

BASE_DIR = Path(__file__).resolve().parent
SPLIT_DIR = BASE_DIR / "datasets" / "url_phishing" / "splits"

train_df = pd.read_csv(SPLIT_DIR / "hostname_train.csv")
test_df = pd.read_csv(SPLIT_DIR / "hostname_test.csv")


# Verify hostname separation using the original dataset

from urllib.parse import urlsplit

original_df = pd.read_csv(
    BASE_DIR / "datasets" / "url_phishing"
    / "trustlens_url_features.csv",
    keep_default_na=False
)

def get_hostname(url):
    try:
        parsed = urlsplit(
            url if "://" in url else "http://" + url
        )
        return (parsed.hostname or "").lower()
    except ValueError:
        return ""

original_df["hostname"] = (
    original_df["URL"].apply(get_hostname)
)

# Recreate the exact grouped split indices
from sklearn.model_selection import GroupShuffleSplit

X_original = original_df.drop(
    columns=["URL", "hostname", "label", "TLD"]
)
y_original = original_df["label"]

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(
        X_original,
        y_original,
        groups=original_df["hostname"]
    )
)

train_hosts = set(
    original_df.iloc[train_idx]["hostname"]
)

test_hosts = set(
    original_df.iloc[test_idx]["hostname"]
)

overlap = train_hosts.intersection(test_hosts)

print("\nHOSTNAME LEAKAGE VERIFICATION")
print("Training hostnames:", len(train_hosts))
print("Testing hostnames:", len(test_hosts))
print("Hostname overlap:", len(overlap))

assert len(overlap) == 0, "Hostname leakage detected!"


print("Training hostnames:", len(train_hosts))
print("Testing hostnames:", len(test_hosts))
print("Hostname overlap:", len(overlap))

assert len(overlap) == 0, "Hostname leakage detected!"

X_train = train_df.drop(columns=["label"])
y_train = (train_df["label"] == 0).astype(int)

X_test = test_df.drop(columns=["label"])
y_test = (test_df["label"] == 0).astype(int)

experiments = {
    "Full model": list(X_train.columns),
    "Without HTTPS": [
        col for col in X_train.columns if col != "IsHTTPS"
    ],
    "HTTPS only": ["IsHTTPS"]
}

results = []

for experiment_name, features in experiments.items():
    print(f"\nTraining: {experiment_name}")

    model = RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train[features], y_train)

    predictions = model.predict(X_test[features])
    probabilities = model.predict_proba(X_test[features])[:, 1]

    metrics = {
        "Experiment": experiment_name,
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(y_test, predictions),
        "Recall": recall_score(y_test, predictions),
        "F1": f1_score(y_test, predictions),
        "ROC_AUC": roc_auc_score(y_test, probabilities),
        "PR_AUC": average_precision_score(y_test, probabilities)
    }

    results.append(metrics)

results_df = pd.DataFrame(results)

print("\nHOSTNAME-GROUPED ABLATION RESULTS")
print("=" * 65)
print(results_df.to_string(index=False, float_format="%.4f"))

output_path = BASE_DIR / "models" / "url_ablation_results.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
results_df.to_csv(output_path, index=False)

print("\nResults saved to:", output_path)
