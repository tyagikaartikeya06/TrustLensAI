import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix
)

BASE = Path(__file__).resolve().parent
SPLITS = BASE / "datasets" / "url_phishing" / "splits"
MODELS = BASE / "models"
OUT = BASE / "research" / "15_URL_Model_Comparison"

OUT.mkdir(parents=True, exist_ok=True)

train = pd.read_csv(SPLITS / "hostname_train.csv")
test = pd.read_csv(SPLITS / "hostname_test.csv")

X_train = train.drop(columns=["label"])
y_train = (train["label"] == 0).astype(int)

X_test = test.drop(columns=["label"])
y_test = (test["label"] == 0).astype(int)

assert list(X_train.columns) == list(X_test.columns)

baseline_path = MODELS / "random_forest_hostname_grouped.pkl"
baseline = joblib.load(baseline_path)

models = {
    "Random Forest (existing)": baseline,
    "Extra Trees": ExtraTreesClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ),
    "HistGradientBoosting": HistGradientBoostingClassifier(
        max_iter=150,
        learning_rate=0.1,
        max_leaf_nodes=31,
        random_state=42
    )
}

results = []

for name, model in models.items():
    print(f"\nEvaluating: {name}", flush=True)

    if name != "Random Forest (existing)":
        if name == "HistGradientBoosting":
            weights = compute_sample_weight("balanced", y_train)
            model.fit(X_train, y_train, sample_weight=weights)
        else:
            model.fit(X_train, y_train)

        safe_name = name.lower().replace(" ", "_").replace("(", "").replace(")", "")
        joblib.dump(model, OUT / f"{safe_name}.joblib")

    raw_predictions = model.predict(X_test)

    if name == "Random Forest (existing)":
        predictions = (raw_predictions == 0).astype(int)
        phishing_index = list(model.classes_).index(0)
        probabilities = model.predict_proba(X_test)[:, phishing_index]
    else:
        predictions = raw_predictions
        probabilities = model.predict_proba(X_test)[:, 1]

    row = {
        "model": name,
        "accuracy": accuracy_score(y_test, predictions),
        "phishing_precision": precision_score(y_test, predictions, zero_division=0),
        "phishing_recall": recall_score(y_test, predictions, zero_division=0),
        "phishing_f1": f1_score(y_test, predictions, zero_division=0),
        "roc_auc": roc_auc_score(y_test, probabilities),
        "pr_auc": average_precision_score(y_test, probabilities),
        "confusion_matrix_labels": ["phishing", "legitimate"],
        "confusion_matrix": confusion_matrix(y_test, predictions).tolist()
    }
    results.append(row)

    print(json.dumps(row, indent=2), flush=True)

with open(OUT / "model_comparison.json", "w", encoding="utf-8") as f:
    json.dump({
        "dataset": "TrustLens URL features",
        "split": "existing hostname-grouped 80:20 split",
        "random_state": 42,
        "training_records": len(train),
        "testing_records": len(test),
        "feature_count": X_train.shape[1],
        "positive_class": "phishing (label 0)",
        "results": results
    }, f, indent=2)

pd.DataFrame(results).drop(
    columns=["confusion_matrix_labels", "confusion_matrix"]
).to_csv(OUT / "model_comparison.csv", index=False)

print("\nComparison saved to:", OUT.resolve())
