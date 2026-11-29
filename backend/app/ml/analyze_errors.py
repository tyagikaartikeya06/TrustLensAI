
from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datasets"
MODEL_DIR = BASE_DIR / "models"

df1 = pd.read_csv(DATA_DIR / "messages.csv", encoding="utf-8-sig")
df2 = pd.read_csv(DATA_DIR / "messages_v2.csv", encoding="utf-8-sig")

df = pd.concat([df1, df2], ignore_index=True)
df = df.dropna(subset=["message", "label"])
df["message"] = df["message"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.lower()
df = df[df["label"].isin(["scam", "legitimate"])]
df = df.drop_duplicates(subset=["message"]).reset_index(drop=True)

X = df["message"]
y = df["label"]

_, X_test, _, y_test = train_test_split(
    X, y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

model_files = {
    "Logistic Regression": "logistic_regression.joblib",
    "Multinomial Naive Bayes": "multinomial_naive_bayes.joblib",
    "Linear SVM": "linear_svm.joblib"
}

for name, filename in model_files.items():
    model = joblib.load(MODEL_DIR / filename)
    predictions = model.predict(X_test)

    errors = pd.DataFrame({
        "message": X_test.values,
        "actual": y_test.values,
        "predicted": predictions
    })

    errors = errors[errors["actual"] != errors["predicted"]]

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    if errors.empty:
        print("No errors on this test split.")
    else:
        for _, row in errors.iterrows():
            print("Message:", row["message"])
            print("Actual:", row["actual"])
            print("Predicted:", row["predicted"])
            print("-" * 40)
