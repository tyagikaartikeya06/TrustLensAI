
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split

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

model_dir = BASE / "models" / "uci_sms"

for name in ["logistic_regression", "linear_svm"]:

    model = joblib.load(model_dir / f"{name}.joblib")
    predictions = model.predict(X_test)

    results = pd.DataFrame({
        "message": X_test.values,
        "actual": y_test.values,
        "predicted": predictions
    })

    false_positives = results[
        (results["actual"] == "ham") &
        (results["predicted"] == "spam")
    ]

    false_negatives = results[
        (results["actual"] == "spam") &
        (results["predicted"] == "ham")
    ]

    print("\n" + "=" * 65)
    print(name.upper())
    print("=" * 65)

    print("\nFALSE POSITIVES: Legitimate messages classified as spam")
    print("Count:", len(false_positives))

    for _, row in false_positives.iterrows():
        print("\nMessage:", row["message"])

    print("\nFALSE NEGATIVES: Spam messages classified as legitimate")
    print("Count:", len(false_negatives))

    for _, row in false_negatives.iterrows():
        print("\nMessage:", row["message"])
