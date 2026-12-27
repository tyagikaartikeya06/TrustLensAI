import json
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from lime.lime_tabular import LimeTabularExplainer

BASE = Path(__file__).resolve().parents[1] / "app" / "ml"
ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE / "models" / "random_forest_hostname_grouped.pkl"
TRAIN_PATH = BASE / "datasets" / "url_phishing" / "splits" / "hostname_train.csv"
TEST_PATH = BASE / "datasets" / "url_phishing" / "splits" / "hostname_test.csv"
SHAP_PATH = ROOT / "research" / "09_SHAP_Results" / "09_SHAP_Importance.csv"
OUT = ROOT / "research" / "19_LIME_SHAP_Overlap"
OUT.mkdir(parents=True, exist_ok=True)

print("Loading model and datasets...")
model = joblib.load(MODEL_PATH)
train = pd.read_csv(TRAIN_PATH)
test = pd.read_csv(TEST_PATH)

features = [c for c in train.columns if c != "label"]
X_train = train[features]
X_test = test[features]

X_explain = X_test.sample(n=min(500, len(X_test)), random_state=42)

print("Records explained:", len(X_explain))
print("Features:", len(features))

explainer = LimeTabularExplainer(
    training_data=X_train.to_numpy(),
    feature_names=features,
    class_names=["Phishing", "Legitimate"],
    mode="classification",
    discretize_continuous=True,
    random_state=42
)

importance = np.zeros(len(features), dtype=float)

print("\nGenerating LIME explanations...")
for i, (_, row) in enumerate(X_explain.iterrows(), start=1):
    explanation = explainer.explain_instance(
        row.to_numpy(),
        model.predict_proba,
        labels=(0,),
        num_features=len(features),
        num_samples=3000
    )

    for feature_index, weight in explanation.as_map()[0]:
        importance[feature_index] += abs(weight)

    if i % 50 == 0:
        print(f"Processed {i}/{len(X_explain)}")

importance /= len(X_explain)

lime_df = pd.DataFrame({
    "Feature": features,
    "Mean_Absolute_LIME": importance
}).sort_values("Mean_Absolute_LIME", ascending=False)

lime_df.to_csv(OUT / "lime_global_importance.csv", index=False)

shap_df = pd.read_csv(SHAP_PATH).sort_values(
    "Mean_Absolute_SHAP", ascending=False
)

shap_rank = shap_df["Feature"].tolist()
lime_rank = lime_df["Feature"].tolist()

comparisons = {}
for k in (5, 10, 15):
    shap_top = set(shap_rank[:k])
    lime_top = set(lime_rank[:k])
    overlap = shap_top & lime_top
    union = shap_top | lime_top

    comparisons[str(k)] = {
        "k": k,
        "overlap_count": len(overlap),
        "overlap_percentage": round(100 * len(overlap) / k, 2),
        "jaccard_similarity": round(len(overlap) / len(union), 4),
        "shared_features": sorted(overlap),
        "shap_only": sorted(shap_top - lime_top),
        "lime_only": sorted(lime_top - shap_top)
    }

report = {
    "model": "Hostname-grouped Random Forest",
    "sample_size": len(X_explain),
    "feature_count": len(features),
    "lime_samples_per_explanation": 3000,
    "class_explained": "Phishing (label 0)",
    "aggregation": "Mean absolute local LIME weights across 500 records",
    "top_k_comparison": comparisons
}

with open(OUT / "lime_shap_overlap_metrics.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("\nGLOBAL LIME FEATURE IMPORTANCE")
print(lime_df.to_string(index=False, float_format="%.6f"))

print("\nSHAP-LIME TOP-K OVERLAP")
print(json.dumps(comparisons, indent=2))

print("\nExperiment completed. Results:", OUT)
