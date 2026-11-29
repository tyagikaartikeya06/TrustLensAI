
import json
import numpy as np
import pandas as pd
import joblib

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict
from sklearn.metrics import (
    precision_recall_curve,
    precision_score,
    recall_score,
    f1_score,
    accuracy_score,
    confusion_matrix,
    classification_report
)

BASE = Path(__file__).resolve().parent

# Load and clean the dataset
df = pd.read_csv(
    BASE / "datasets/uci_sms/uci_sms_clean.csv",
    encoding="utf-8"
)

df["message"] = df["message"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.lower()

df = df[df["label"].isin(["ham", "spam"])]
df = df[df["message"] != ""]
df = df.drop_duplicates(subset=["message"]).reset_index(drop=True)

X = df["message"]
y = df["label"]

# Reproduce the original 80:20 split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Test records:", len(X_test))

# Define the model pipeline
def create_model():
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )),
        ("classifier", LinearSVC(
            class_weight="balanced",
            random_state=42
        ))
    ])

# Generate out-of-fold decision scores using training data only
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

print("\nGenerating training-only out-of-fold scores...")

oof_scores = cross_val_predict(
    create_model(),
    X_train,
    y_train,
    cv=cv,
    method="decision_function",
    n_jobs=-1
)

# Find threshold that maximises spam F1
precision, recall, thresholds = precision_recall_curve(
    y_train,
    oof_scores,
    pos_label="spam"
)

f1_values = (
    2 * precision[:-1] * recall[:-1] /
    (precision[:-1] + recall[:-1] + 1e-12)
)

best_index = int(np.argmax(f1_values))
best_threshold = float(thresholds[best_index])

print("\nThreshold selection (training data only)")
print("Default threshold:", 0.0)
print("Selected threshold:", round(best_threshold, 6))
print("Training OOF spam precision:", round(float(precision[best_index]), 4))
print("Training OOF spam recall:", round(float(recall[best_index]), 4))
print("Training OOF spam F1:", round(float(f1_values[best_index]), 4))

# Fit final model on the complete training portion
final_model = create_model()
final_model.fit(X_train, y_train)

# Get decision scores for the untouched test set
test_scores = final_model.decision_function(X_test)

# Evaluate default and tuned thresholds
threshold_results = {}

for name, threshold in {
    "default": 0.0,
    "tuned": best_threshold
}.items():

    predictions = np.where(
        test_scores >= threshold,
        "spam",
        "ham"
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=["spam", "ham"]
    )

    result = {
        "threshold": float(threshold),
        "accuracy": float(accuracy_score(y_test, predictions)),
        "spam_precision": float(precision_score(
            y_test, predictions,
            pos_label="spam",
            zero_division=0
        )),
        "spam_recall": float(recall_score(
            y_test, predictions,
            pos_label="spam",
            zero_division=0
        )),
        "spam_f1": float(f1_score(
            y_test, predictions,
            pos_label="spam",
            zero_division=0
        )),
        "confusion_matrix_labels": ["spam", "ham"],
        "confusion_matrix": matrix.tolist(),
        "classification_report": classification_report(
            y_test,
            predictions,
            labels=["spam", "ham"],
            output_dict=True,
            zero_division=0
        )
    }

    threshold_results[name] = result

    print("\n" + "=" * 55)
    print(name.upper(), "THRESHOLD")
    print("=" * 55)
    print("Threshold:", round(threshold, 6))
    print("Accuracy:", round(result["accuracy"], 4))
    print("Spam precision:", round(result["spam_precision"], 4))
    print("Spam recall:", round(result["spam_recall"], 4))
    print("Spam F1:", round(result["spam_f1"], 4))
    print("\nConfusion matrix (spam, ham):")
    print(matrix)

# Save final model and threshold
model_dir = BASE / "models" / "uci_sms"
report_dir = BASE / "reports" / "uci_sms"

model_dir.mkdir(parents=True, exist_ok=True)
report_dir.mkdir(parents=True, exist_ok=True)

joblib.dump(
    final_model,
    model_dir / "linear_svm_threshold_tuned.joblib"
)

report = {
    "dataset_size": len(df),
    "training_size": len(X_train),
    "test_size": len(X_test),
    "threshold_selection": "Five-fold out-of-fold training scores; maximum spam F1",
    "selected_threshold": best_threshold,
    "test_results": threshold_results,
    "note": (
        "Decision scores are not calibrated probabilities. "
        "The held-out test set was not used for threshold selection. "
        "Results measure SMS spam classification, not confirmed financial fraud."
    )
}

with open(
    report_dir / "threshold_tuning_results.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(report, file, indent=4)

with open(
    model_dir / "linear_svm_threshold.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump({"threshold": best_threshold}, file, indent=4)

print("\nThreshold experiment completed.")
print("Model saved:", model_dir / "linear_svm_threshold_tuned.joblib")
print("Threshold saved:", model_dir / "linear_svm_threshold.json")
print("Report saved:", report_dir / "threshold_tuning_results.json")
