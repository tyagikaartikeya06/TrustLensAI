import sys
import json
import time
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

sys.path.insert(0, "backend")

from app.ml.claim_verification.bm25_retriever import retrieve_evidence_bm25
from app.ml.claim_verification.claim_verifier import verify_claim

BASE = Path("backend/research/claim_verification")
INPUT = BASE / "fever_cached_sample_200.csv"
OUTPUT = BASE / "fever_original_200_results.csv"
METRICS = BASE / "fever_original_200_metrics.json"

sample = pd.read_csv(INPUT)
results = []

for position, row in sample.iterrows():
    claim = row["claim"]
    expected = row["label"]
    titles = json.loads(row["article_titles"])

    print(f"\n[{position + 1}/{len(sample)}] Claim ID: {row['id']}")
    start = time.perf_counter()

    try:
        evidence = retrieve_evidence_bm25(claim, titles, top_k=3)
        prediction = verify_claim(claim, evidence)
        elapsed = round(time.perf_counter() - start, 3)

        predicted = prediction["label"]

        print("Expected:", expected, "| Predicted:", predicted)
        print("Correct:", expected == predicted, "| Time:", elapsed)

        results.append({
            "claim_id": row["id"],
            "claim": claim,
            "expected_label": expected,
            "predicted_label": predicted,
            "correct": expected == predicted,
            "retrieved_passages": len(evidence),
            "evidence_used": json.dumps(prediction["evidence_used"]),
            "evidence_details": json.dumps(prediction["evidence_details"]),
            "explanation": prediction["explanation"],
            "latency_seconds": elapsed,
            "status": "success"
        })

    except Exception as exc:
        elapsed = round(time.perf_counter() - start, 3)
        print("ERROR:", str(exc))

        results.append({
            "claim_id": row["id"],
            "claim": claim,
            "expected_label": expected,
            "predicted_label": "ERROR",
            "correct": False,
            "retrieved_passages": 0,
            "evidence_used": "[]",
            "evidence_details": "[]",
            "explanation": str(exc),
            "latency_seconds": elapsed,
            "status": "error"
        })

    pd.DataFrame(results).to_csv(OUTPUT, index=False)

successful = [r for r in results if r["status"] == "success"]

if successful:
    y_true = [r["expected_label"] for r in successful]
    y_pred = [r["predicted_label"] for r in successful]

    metrics = {
        "dataset": "FEVER cache-matched balanced subset",
        "sample_size": len(sample),
        "successful_predictions": len(successful),
        "failed_predictions": len(results) - len(successful),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(
            y_true, y_pred,
            labels=["SUPPORTS", "REFUTES"],
            average="macro",
            zero_division=0
        )),
        "mean_latency_seconds": round(
            sum(r["latency_seconds"] for r in successful) / len(successful), 3
        ),
        "median_latency_seconds": round(
            float(pd.Series([r["latency_seconds"] for r in successful]).median()), 3
        ),
        "p95_latency_seconds": round(
            float(pd.Series([r["latency_seconds"] for r in successful]).quantile(0.95)), 3
        ),
        "confusion_matrix_labels": ["SUPPORTS", "REFUTES"],
        "confusion_matrix": confusion_matrix(
            y_true, y_pred,
            labels=["SUPPORTS", "REFUTES"]
        ).tolist(),
        "classification_report": classification_report(
            y_true, y_pred,
            labels=["SUPPORTS", "REFUTES"],
            output_dict=True,
            zero_division=0
        )
    }

    with open(METRICS, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=4)

    print("\n===== ORIGINAL VERIFIER: 200-CLAIM BASELINE =====")
    print("Successful:", len(successful))
    print("Failed:", len(results) - len(successful))
    print("Accuracy:", round(metrics["accuracy"] * 100, 2), "%")
    print("Macro-F1:", round(metrics["macro_f1"], 4))
    print("Mean latency:", metrics["mean_latency_seconds"], "seconds")
    print("Confusion matrix:", metrics["confusion_matrix"])
    print("Results:", OUTPUT)
    print("Metrics:", METRICS)
else:
    print("No successful predictions.")
