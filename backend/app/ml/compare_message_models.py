import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datasets"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

# Load and combine both datasets
df1 = pd.read_csv(DATA_DIR / "messages.csv", encoding="utf-8-sig")
df2 = pd.read_csv(DATA_DIR / "messages_v2.csv", encoding="utf-8-sig")

df = pd.concat([df1, df2], ignore_index=True)
df = df.dropna(subset=["message", "label"])
df["message"] = df["message"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.lower()
df = df[df["message"] != ""]
df = df[df["label"].isin(["scam", "legitimate"])]
df = df.drop_duplicates(subset=["message"]).reset_index(drop=True)

X = df["message"]
y = df["label"]

print("Total messages:", len(df))
print("\nClass distribution:")
print(y.value_counts())

# Same split for all three algorithms
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ),
    "Multinomial Naive Bayes": MultinomialNB(),
    "Linear SVM": LinearSVC(
        class_weight="balanced",
        random_state=42
    )
}

results = {}

for name, classifier in models.items():
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )),
        ("classifier", classifier)
    ])

    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test,
        predictions,
        labels=["scam", "legitimate"],
        average="macro",
        zero_division=0
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=["scam", "legitimate"]
    )

    results[name] = {
        "accuracy": round(float(accuracy), 4),
        "macro_precision": round(float(precision), 4),
        "macro_recall": round(float(recall), 4),
        "macro_f1": round(float(f1), 4),
        "confusion_matrix_labels": ["scam", "legitimate"],
        "confusion_matrix": matrix.tolist(),
        "classification_report": classification_report(
            y_test,
            predictions,
            labels=["scam", "legitimate"],
            output_dict=True,
            zero_division=0
        )
    }

    model_filename = (
        name.lower().replace(" ", "_") + ".joblib"
    )
    joblib.dump(pipeline, MODEL_DIR / model_filename)

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)
    print("Accuracy:", round(accuracy, 4))
    print("Macro Precision:", round(precision, 4))
    print("Macro Recall:", round(recall, 4))
    print("Macro F1:", round(f1, 4))
    print("\nConfusion Matrix (scam, legitimate):")
    print(matrix)
    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        labels=["scam", "legitimate"],
        zero_division=0
    ))

# Save complete comparison report
report = {
    "dataset_size": len(df),
    "training_size": len(X_train),
    "testing_size": len(X_test),
    "test_size_ratio": 0.30,
    "random_state": 42,
    "dataset_note": "Synthetic development dataset; not suitable for real-world performance claims.",
    "results": results
}

report_path = REPORT_DIR / "model_comparison.json"

with open(report_path, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\nComparison completed.")
print("Report saved at:", report_path)
print("Models saved in:", MODEL_DIR)
