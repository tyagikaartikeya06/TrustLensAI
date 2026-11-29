
import pandas as pd
import json

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.metrics import make_scorer, precision_score, recall_score, f1_score

BASE = Path(__file__).resolve().parent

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

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scoring = {
    "accuracy": "accuracy",
    "macro_precision": "precision_macro",
    "macro_recall": "recall_macro",
    "macro_f1": "f1_macro",
    "spam_precision": make_scorer(
        precision_score,
        pos_label="spam",
        zero_division=0
    ),
    "spam_recall": make_scorer(
        recall_score,
        pos_label="spam",
        zero_division=0
    ),
    "spam_f1": make_scorer(
        f1_score,
        pos_label="spam",
        zero_division=0
    )
}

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

all_results = {}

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

    scores = cross_validate(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=False,
        n_jobs=-1
    )

    all_results[name] = {}

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    for metric in scoring:
        values = scores["test_" + metric]

        mean = values.mean()
        std = values.std()

        all_results[name][metric] = {
            "fold_scores": values.tolist(),
            "mean": float(mean),
            "std": float(std)
        }

        print(
            f"{metric}: {mean:.4f} "
            f"(+/- {std:.4f})"
        )

report_dir = BASE / "reports/uci_sms"
report_dir.mkdir(parents=True, exist_ok=True)

output = report_dir / "cross_validation_results.json"

with open(output, "w", encoding="utf-8") as file:
    json.dump(all_results, file, indent=4)

print("\nCross-validation completed.")
print("Report saved at:", output)
