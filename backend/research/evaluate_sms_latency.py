import sys
import time
import statistics
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from app.services.sms_ml_detector import analyze_sms_ml
from app.services.message_detector import analyze_message
from app.api.routes.messages import analyze_message_endpoint
from app.schemas.message import MessageAnalyzeRequest

data = Path("backend/research/14_Independent_SMS_Challenge_Set/trustlens_sms_challenge_100_v1.csv")
out = Path("backend/research/17_SMS_Latency_Evaluation")
out.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(data)
records = []

# Warm-up calls, excluded from measurement
for msg in df["message_text"].head(5):
    analyze_sms_ml(str(msg))
    analyze_message(str(msg))
    analyze_message_endpoint(MessageAnalyzeRequest(message=str(msg), source="sms"))

for _, row in df.iterrows():
    msg = str(row["message_text"])

    start = time.perf_counter()
    analyze_sms_ml(msg)
    svm_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    analyze_message(msg)
    rules_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    analyze_message_endpoint(MessageAnalyzeRequest(message=msg, source="sms"))
    combined_ms = (time.perf_counter() - start) * 1000

    records.append({
        "challenge_record_id": row["challenge_record_id"],
        "svm_latency_ms": svm_ms,
        "rule_latency_ms": rules_ms,
        "combined_latency_ms": combined_ms
    })

result = pd.DataFrame(records)
result.to_csv(out / "sms_latency_per_record.csv", index=False)

summary = {}
for col in ["svm_latency_ms", "rule_latency_ms", "combined_latency_ms"]:
    values = result[col]
    summary[col] = {
        "mean_ms": round(values.mean(), 3),
        "median_ms": round(values.median(), 3),
        "p95_ms": round(values.quantile(.95), 3),
        "max_ms": round(values.max(), 3),
        "std_ms": round(values.std(), 3)
    }

import json
(out / "sms_latency_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

print(json.dumps(summary, indent=2))
print("\nSaved:", out)
