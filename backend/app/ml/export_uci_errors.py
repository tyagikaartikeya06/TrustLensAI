
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split

BASE = Path(__file__).resolve().parent

df = pd.read_csv(
    BASE / "datasets/uci_sms/uci_sms_clean.csv"
)

df["message"] = df["message"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.lower()

df = df[df["label"].isin(["ham", "spam"])]
df = df[df["message"] != ""]
df = df.drop_duplicates(subset=["message"]).reset_index(drop=True)

X = df["message"]
y = df["label"]

_, X_test, _, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

model_dir = BASE / "models" / "uci_sms"
all_errors = []

for name in ["logistic_regression", "linear_svm"]:

    model = joblib.load(model_dir / f"{name}.joblib")
    predictions = model.predict(X_test)

    results = pd.DataFrame({
        "model": name,
        "message": X_test.values,
        "actual": y_test.values,
        "predicted": predictions
    })

    results["error_type"] = results.apply(
        lambda row: (
            "false_positive"
            if row["actual"] == "ham"
            else "false_negative"
        ) if row["actual"] != row["predicted"] else "correct",
        axis=1
    )

    errors = results[results["error_type"] != "correct"]
    all_errors.append(errors)

output = pd.concat(all_errors, ignore_index=True)

report_dir = BASE / "reports" / "uci_sms"
report_dir.mkdir(parents=True, exist_ok=True)

output.to_csv(
    report_dir / "test_error_analysis.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Error analysis exported successfully.")
print("\nErrors by model and type:")
print(output.groupby(["model", "error_type"]).size())
print("\nSaved:", report_dir / "test_error_analysis.csv")
