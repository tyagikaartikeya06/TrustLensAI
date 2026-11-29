
import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.dummy import DummyClassifier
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
DATA_PATH = BASE_DIR / "datasets" / "uci_sms" / "uci_sms_clean.csv"
MODEL_DIR = BASE_DIR / "models" / "uci_sms"
REPORT_DIR = BASE_DIR / "reports" / "uci_sms"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load cleaned UCI dataset
df = pd.read_csv(DATA_PATH, encoding="utf-8")

df = df.dropna(subset=["label", "message"])
df["label"] = df["label"].astype(str).str.strip().str.lower()
df["message"] = df["message"].astype(str).str.strip()
df = df[df["label"].isin(["ham", "spam"])]
df = df[df["message"] != ""]
df = df.drop_duplicates(subset=["message"]).reset_index(drop=True)

X = df["message"]
y = df["label"]

print("Dataset size:", len(df))
print("\nClass distribution:")
print(y.value_counts())

# Stratified 80:20 split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# Majority-class baseline
models = {
    "Majority Baseline": DummyClassifier(strategy="most_frequent"),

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

    if name == "Majority Baseline":
        model = classifier
    else:
        model = Pipeline([
            ("tfidf", TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_features=10000,
                sublinear_tf=True
            )),
            ("classifier", classifier)
        ])

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test,
        predictions,
        labels=["spam", "ham"],
        average="macro",
        zero_division=0
    )

    spam_precision, spam_recall, spam_f1, _ = (
        precision_recall_fscore_support(
            y_test,
            predictions,
            labels=["spam", "ham"],
            average="binary",
	    pos_label="spam",
            zero_division=0
        )
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=["spam", "ham"]
    )

    results[name] = {
        "accuracy": float(accuracy),
        "macro_precision": float(precision),
        "macro_recall": float(recall),
        "macro_f1": float(f1),
        "spam_precision": float(spam_precision),
        "spam_recall": float(spam_recall),
        "spam_f1": float(spam_f1),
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

    if name != "Majority Baseline":
        filename = name.lower().replace(" ", "_") + ".joblib"
        joblib.dump(model, MODEL_DIR / filename)

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)
    print("Accuracy:", round(accuracy, 4))
    print("Macro Precision:", round(precision, 4))
    print("Macro Recall:", round(recall, 4))
    print("Macro F1:", round(f1, 4))
    print("Spam Precision:", round(float(spam_precision), 4))
    print("Spam Recall:", round(float(spam_recall), 4))
    print("Spam F1:", round(float(spam_f1), 4))
    print("\nConfusion Matrix (spam, ham):")
    print(matrix)
    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        labels=["spam", "ham"],
        zero_division=0
    ))

report = {
    "dataset": "UCI SMS Spam Collection",
    "dataset_size": len(df),
    "training_size": len(X_train),
    "testing_size": len(X_test),
    "split_ratio": "80:20",
    "random_state": 42,
    "positive_class": "spam",
    "dataset_note": (
        "SMS spam benchmark. Spam does not necessarily mean "
        "confirmed financial fraud."
    ),
    "results": results
}

report_path = REPORT_DIR / "uci_model_comparison.json"

with open(report_path, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\nExperiment completed.")
print("Report saved at:", report_path)
print("Models saved at:", MODEL_DIR)
