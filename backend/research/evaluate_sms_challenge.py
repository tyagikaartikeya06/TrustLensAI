import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, matthews_corrcoef,
    balanced_accuracy_score
)

from app.api.routes.messages import analyze_message_endpoint
from app.schemas.message import MessageAnalyzeRequest
from app.services.message_detector import analyze_message
from app.services.sms_ml_detector import analyze_sms_ml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research" / "14_Independent_SMS_Challenge_Set" / "trustlens_sms_challenge_100_v1.csv"
OUT = ROOT / "research" / "16_SMS_Independent_Challenge_Evaluation"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA)
label_map = {"legitimate": 0, "phishing": 1}
y_true = df["challenge_label"].map(label_map)

records = []

for _, row in df.iterrows():
    message = str(row["message_text"])
    truth = int(label_map[row["challenge_label"]])

    fraud = analyze_message(message)
    ml = analyze_sms_ml(message)

    # SVM-only prediction
    svm_pred = None
    if ml.get("available", False):
        svm_pred = 1 if ml.get("is_spam", False) else 0

    # Transparent rule-only binary mapping:
    # any detected fraud indicator = phishing; no indicators = legitimate.
    rule_pred = 1 if fraud.get("fraud_indicators_count", 0) > 0 else 0

    # Run the actual FastAPI endpoint decision logic.
    request = MessageAnalyzeRequest(
        message=message,
        source="sms"
    )
    app_result = analyze_message_endpoint(request)
    verdict = app_result.verdict

    if verdict in ("Likely fraudulent or false", "Suspicious"):
        combined_pred = 1
    elif verdict == "Likely genuine":
        combined_pred = 0
    else:
        combined_pred = None

    records.append({
        "challenge_record_id": row["challenge_record_id"],
        "true_label": truth,
        "true_label_name": row["challenge_label"],
        "svm_prediction": svm_pred,
        "rule_prediction": rule_pred,
        "combined_verdict": verdict,
        "combined_prediction": combined_pred,
        "ml_available": bool(ml.get("available", False)),
        "ml_fallback_used": bool(ml.get("fallback_used", False)),
        "decision_score": ml.get("decision_score"),
        "threshold": ml.get("threshold"),
        "fraud_risk": fraud.get("fraud_risk"),
        "fraud_indicators_count": fraud.get("fraud_indicators_count", 0),
        "has_credential_risk": fraud.get("has_credential_risk", False),
        "message_text": message
    })

results = pd.DataFrame(records)
results.to_csv(OUT / "sms_challenge_predictions.csv", index=False)

def evaluate(name, predictions, truth):
    valid = predictions.notna()
    yt = truth[valid].astype(int)
    yp = predictions[valid].astype(int)

    if len(yt) == 0:
        return {"name": name, "evaluated": 0}

    return {
        "name": name,
        "evaluated": int(len(yt)),
        "coverage": round(float(len(yt) / len(truth)), 4),
        "accuracy": round(float(accuracy_score(yt, yp)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(yt, yp)), 4),
        "precision_phishing": round(float(precision_score(yt, yp, pos_label=1, zero_division=0)), 4),
        "recall_phishing": round(float(recall_score(yt, yp, pos_label=1, zero_division=0)), 4),
        "f1_phishing": round(float(f1_score(yt, yp, pos_label=1, zero_division=0)), 4),
        "macro_f1": round(float(f1_score(yt, yp, average="macro", zero_division=0)), 4),
        "mcc": round(float(matthews_corrcoef(yt, yp)), 4),
        "confusion_matrix_labels_[legitimate,phishing]": confusion_matrix(
            yt, yp, labels=[0, 1]
        ).tolist(),
        "classification_report": classification_report(
            yt, yp, labels=[0, 1],
            target_names=["legitimate", "phishing"],
            output_dict=True, zero_division=0
        )
    }

svm_predictions = pd.to_numeric(results["svm_prediction"], errors="coerce")
rule_predictions = pd.to_numeric(results["rule_prediction"], errors="coerce")
combined_predictions = pd.to_numeric(results["combined_prediction"], errors="coerce")

summary = {
    "dataset": str(DATA),
    "total_records": int(len(results)),
    "label_counts": df["challenge_label"].value_counts().to_dict(),
    "evaluation_notes": [
        "Challenge set was not used for training or threshold tuning.",
        "SVM-only uses the saved model and its existing threshold.",
        "Rule-only maps any detected fraud indicator to phishing.",
        "Combined predictions call the actual FastAPI endpoint decision function.",
        "Suspicious is mapped to phishing; Likely genuine to legitimate.",
        "Inconclusive predictions are abstentions and excluded from selective binary metrics.",
        "The challenge set is a small balanced convenience sample, not a population-representative test."
    ],
    "svm_only": evaluate("SVM-only", svm_predictions, y_true),
    "rule_only": evaluate("Rule-only", rule_predictions, y_true),
    "combined_selective": evaluate("Combined application (decisive cases only)", combined_predictions, y_true),
    "combined_verdict_counts": results["combined_verdict"].value_counts(dropna=False).to_dict(),
    "combined_inconclusive_count": int(combined_predictions.isna().sum()),
    "ml_available_count": int(results["ml_available"].sum()),
    "ml_fallback_count": int(results["ml_fallback_used"].sum())
}

with open(OUT / "sms_challenge_metrics.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print(json.dumps(summary, indent=2, ensure_ascii=False))
print("\nSaved files:")
print(OUT / "sms_challenge_predictions.csv")
print(OUT / "sms_challenge_metrics.json")




