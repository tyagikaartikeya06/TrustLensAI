import json
import time
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix
)
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "app/ml/datasets/url_phishing/splits"
OUT = ROOT / "app/ml/research/18_URL_XGBOOST_LIGHTGBM"
OUT.mkdir(parents=True, exist_ok=True)

train = pd.read_csv(DATA / "hostname_train.csv")
test = pd.read_csv(DATA / "hostname_test.csv")

features = [c for c in train.columns if c != "label"]
X_train = train[features]
X_test = test[features]

# Dataset convention: 0 = phishing, 1 = legitimate.
y_train = (train["label"] == 0).astype(int)
y_test = (test["label"] == 0).astype(int)

weights = compute_sample_weight("balanced", y_train)

models = {
    "XGBoost": XGBClassifier(
        n_estimators=300, max_depth=8, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8,
        objective="binary:logistic", eval_metric="logloss",
        random_state=42, n_jobs=4
    ),
    "LightGBM": LGBMClassifier(
        n_estimators=300, num_leaves=31, learning_rate=0.05,
        class_weight="balanced", random_state=42,
        n_jobs=4, verbosity=-1
    )
}

results = {}

for name, model in models.items():
    print(f"\nTraining {name}...")
    start = time.perf_counter()

    if name == "XGBoost":
        model.fit(X_train, y_train, sample_weight=weights)
    else:
        model.fit(X_train, y_train)

    train_seconds = time.perf_counter() - start

    pred = model.predict(X_test).astype(int)
    prob = model.predict_proba(X_test)[:, 1]

    metrics = {
        "model": name,
        "training_seconds": round(train_seconds, 4),
        "test_records": int(len(y_test)),
        "accuracy": float(accuracy_score(y_test, pred)),
        "phishing_precision": float(precision_score(y_test, pred, zero_division=0)),
        "phishing_recall": float(recall_score(y_test, pred, zero_division=0)),
        "phishing_f1": float(f1_score(y_test, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, prob)),
        "pr_auc": float(average_precision_score(y_test, prob)),
        "misclassification_rate": float(1 - accuracy_score(y_test, pred)),
        "confusion_matrix_phishing_legitimate": confusion_matrix(
            y_test, pred, labels=[1, 0]
        ).tolist()
    }

    results[name] = metrics

    if name == "XGBoost":
        model.save_model(str(OUT / "xgboost_model.json"))
    else:
        model.booster_.save_model(str(OUT / "lightgbm_model.txt"))

    print(json.dumps(metrics, indent=2))

with open(OUT / "xgboost_lightgbm_metrics.json", "w") as f:
    json.dump({
        "dataset": "PhiUSIIL hostname-grouped split",
        "training_records": len(train),
        "test_records": len(test),
        "feature_count": len(features),
        "features": features,
        "label_mapping": {"0": "phishing", "1": "legitimate"},
        "results": results
    }, f, indent=2)

pd.DataFrame(results.values()).to_csv(
    OUT / "xgboost_lightgbm_comparison.csv", index=False
)

print("\nBoth model evaluations completed.")
print("Results directory:", OUT)
