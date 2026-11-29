from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "datasets" / "messages.csv"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

MODEL_PATH = MODEL_DIR / "message_classifier.joblib"
REPORT_PATH = REPORT_DIR / "message_evaluation.json"


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

    required_columns = {"message", "label"}
    if not required_columns.issubset(df.columns):
        raise ValueError("CSV must contain message and label columns.")

    df = df.dropna(subset=["message", "label"]).copy()
    df["message"] = df["message"].astype(str).str.strip()
    df["label"] = df["label"].astype(str).str.strip().str.lower()

    df = df[df["message"] != ""]
    df = df[df["label"].isin(["scam", "legitimate"])]

    df = df.drop_duplicates(subset=["message"])

    print("\nDataset size:", len(df))
    print("\nClass distribution:")
    print(df["label"].value_counts())

    if df["label"].nunique() != 2:
        raise ValueError("Both scam and legitimate classes are required.")

    if df["label"].value_counts().min() < 5:
        raise ValueError("At least 5 examples per class are required.")

    X = df["message"]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_features=10000,
                sublinear_tf=True,
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42,
            ),
        ),
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(
        y_test,
        predictions,
        labels=["legitimate", "scam"],
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=["legitimate", "scam"],
    )

    joblib.dump(model, MODEL_PATH)

    results = {
        "experiment": "TF-IDF + Logistic Regression",
        "dataset": DATA_PATH.name,
        "total_samples": len(df),
        "training_samples": len(X_train),
        "testing_samples": len(X_test),
        "class_distribution": {
            str(key): int(value)
            for key, value in df["label"].value_counts().items()
        },
        "accuracy": float(accuracy),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "confusion_matrix_labels": ["legitimate", "scam"],
        "random_state": 42,
        "note": "Small illustrative dataset. Not suitable for research claims."
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\n========== MODEL EVALUATION ==========")
    print("Accuracy:", round(accuracy, 4))
    print("\nClassification report:")
    print(classification_report(y_test, predictions, zero_division=0))
    print("Confusion matrix:")
    print(matrix)

    print("\nModel saved:", MODEL_PATH)
    print("Evaluation saved:", REPORT_PATH)


if __name__ == "__main__":
    main()
