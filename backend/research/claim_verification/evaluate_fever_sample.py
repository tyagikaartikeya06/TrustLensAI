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

from app.ml.claim_verification.bm25_retriever import (
    retrieve_evidence_bm25
)
from app.ml.claim_verification.claim_verifier import verify_claim


BASE = Path("backend/research/claim_verification")
INPUT = BASE / "fever_cached_pilot_sample_20.csv"
OUTPUT = BASE / "fever_bm25_qwen_results_20.csv"
METRICS = BASE / "fever_bm25_qwen_metrics_20.json"

results = []

sample = pd.read_csv(INPUT)

for position, row in sample.iterrows():
    claim = row["claim"]
    expected = row["label"]
    titles = json.loads(row["article_titles"])

    print(f"\n[{position + 1}/{len(sample)}] Claim ID: {row['claim_id']}")
    print("Claim:", claim)

    start = time.perf_counter()

    try:
        evidence = retrieve_evidence_bm25(
            claim,
            titles,
            top_k=3
        )

        prediction = verify_claim(claim, evidence)

        elapsed = round(time.perf_counter() - start, 3)

        predicted_label = prediction["label"]

        print("Expected:", expected)
        print("Predicted:", predicted_label)
        print("Time:", elapsed, "seconds")

        results.append({
            "claim_id": row["claim_id"],
            "claim": claim,
            "expected_label": expected,
            "predicted_label": predicted_label,
            "correct": expected == predicted_label,
            "retrieved_passages": len(evidence),
            "retrieved_paragraphs": json.dumps([
                item["paragraph_index"] for item in evidence
            ]),
            "evidence_used": json.dumps(
                prediction["evidence_used"]
            ),
            "evidence_details": json.dumps(
                prediction["evidence_details"]
            ),
            "explanation": prediction["explanation"],
            "latency_seconds": elapsed,
            "status": "success"
        })

    except Exception as exc:
        elapsed = round(time.perf_counter() - start, 3)

        print("ERROR:", str(exc))

        results.append({
            "claim_id": row["claim_id"],
            "claim": claim,
            "expected_label": expected,
            "predicted_label": "ERROR",
            "correct": False,
            "retrieved_passages": 0,
            "retrieved_paragraphs": "[]",
            "evidence_used": "[]",
            "evidence_details": "[]",
            "explanation": str(exc),
            "latency_seconds": elapsed,
            "status": "error"
        })

    pd.DataFrame(results).to_csv(OUTPUT, index=False)

successful = [
    item for item in results
    if item["status"] == "success"
]

if successful:
    y_true = [item["expected_label"] for item in successful]
    y_pred = [item["predicted_label"] for item in successful]

    accuracy = accuracy_score(y_true, y_pred)
    macro_f1 = f1_score(
        y_true,
        y_pred,
        labels=["SUPPORTS", "REFUTES"],
        average="macro",
        zero_division=0
    )

    metrics = {
        "dataset": "FEVER cached Wikipedia pilot sample",
        "sample_size": len(sample),
        "successful_predictions": len(successful),
        "failed_predictions": len(results) - len(successful),
        "accuracy": round(float(accuracy), 4),
        "macro_f1": round(float(macro_f1), 4),
        "mean_latency_seconds": round(
            sum(item["latency_seconds"] for item in successful)
            / len(successful), 3
        ),
        "confusion_matrix_labels": ["SUPPORTS", "REFUTES"],
        "confusion_matrix": confusion_matrix(
            y_true,
            y_pred,
            labels=["SUPPORTS", "REFUTES"]
        ).tolist(),
        "classification_report": classification_report(
            y_true,
            y_pred,
            labels=["SUPPORTS", "REFUTES"],
            output_dict=True,
            zero_division=0
        )
    }

    with open(METRICS, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)
    print("Successful:", len(successful))
    print("Failed:", len(results) - len(successful))
    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("Macro F1:", round(macro_f1, 4))
    print("Mean latency:", metrics["mean_latency_seconds"], "seconds")
    print("\nConfusion matrix:")
    print(confusion_matrix(
        y_true,
        y_pred,
        labels=["SUPPORTS", "REFUTES"]
    ))
    print("\nResults saved:", OUTPUT)
    print("Metrics saved:", METRICS)

else:
    print("No successful predictions. Check the Ollama API and logs.")
