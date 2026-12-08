
import pandas as pd
import joblib

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parent

SPLIT_DIR = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "splits"
)

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load training and test data
train_df = pd.read_csv(
    SPLIT_DIR / "random_train.csv"
)

random_test_df = pd.read_csv(
    SPLIT_DIR / "random_test.csv"
)

hostname_test_df = pd.read_csv(
    SPLIT_DIR / "hostname_test.csv"
)

# Separate features and labels
X_train = train_df.drop(columns=["label"])
y_train = train_df["label"]

X_random_test = random_test_df.drop(columns=["label"])
y_random_test = random_test_df["label"]

X_hostname_test = hostname_test_df.drop(columns=["label"])
y_hostname_test = hostname_test_df["label"]

# Train Random Forest
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,
    min_samples_split=2,
    min_samples_leaf=1,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

print("Training Random Forest...")
model.fit(X_train, y_train)

def evaluate_model(name, X_test, y_test):
    predictions = model.predict(X_test)

    # Probability that label is 0 (phishing)
    phishing_index = list(model.classes_).index(0)
    phishing_probabilities = model.predict_proba(X_test)[
        :, phishing_index
    ]

    # Convert labels so phishing is the positive class
    actual_phishing = (y_test == 0).astype(int)
    predicted_phishing = (predictions == 0).astype(int)

    print(f"\n{name}")
    print("=" * 55)

    print("Accuracy:",
          round(accuracy_score(y_test, predictions), 4))

    print("Phishing Precision:",
          round(precision_score(
              actual_phishing,
              predicted_phishing,
              zero_division=0
          ), 4))

    print("Phishing Recall:",
          round(recall_score(
              actual_phishing,
              predicted_phishing,
              zero_division=0
          ), 4))

    print("Phishing F1:",
          round(f1_score(
              actual_phishing,
              predicted_phishing,
              zero_division=0
          ), 4))

    print("Phishing ROC-AUC:",
          round(roc_auc_score(
              actual_phishing,
              phishing_probabilities
          ), 4))

    print("Phishing PR-AUC (Average Precision):",
          round(average_precision_score(
              actual_phishing,
              phishing_probabilities
          ), 4))

    print("\nConfusion Matrix")
    print("[[TN, FP],")
    print(" [FN, TP]]")
    print(confusion_matrix(
        actual_phishing,
        predicted_phishing
    ))

# Evaluate on both test sets
evaluate_model(
    "RANDOM TEST SET",
    X_random_test,
    y_random_test
)

evaluate_model(
    "HOSTNAME-GROUPED TEST SET",
    X_hostname_test,
    y_hostname_test
)

# Save model
model_path = MODEL_DIR / "random_forest_url.pkl"
joblib.dump(model, model_path)

print("\nModel saved to:", model_path)
