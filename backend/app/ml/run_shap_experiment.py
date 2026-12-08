
import pandas as pd
import numpy as np
import shap
import joblib
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import date


# ==========================================
# 1. PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[2]

MODEL_PATH = (
    BASE_DIR / "models"
    / "random_forest_hostname_grouped.pkl"
)

SPLIT_DIR = (
    BASE_DIR / "datasets"
    / "url_phishing" / "splits"
)

RESEARCH_DIR = PROJECT_ROOT / "research"
RESEARCH_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_DIR = RESEARCH_DIR / "09_SHAP_Results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD MODEL AND TEST DATA
# ==========================================

print("Loading hostname-grouped Random Forest...")

model = joblib.load(MODEL_PATH)

test_df = pd.read_csv(
    SPLIT_DIR / "hostname_test.csv"
)

X_test = test_df.drop(columns=["label"])
y_test = test_df["label"]

print("Test records:", len(X_test))
print("Features:", len(X_test.columns))
print("Model classes:", model.classes_)

# Explain a reproducible sample of the held-out data.
X_explain = X_test.sample(
    n=min(500, len(X_test)),
    random_state=42
).copy()

y_explain = y_test.loc[X_explain.index]

print("Rows selected for SHAP:", len(X_explain))


# ==========================================
# 3. CREATE SHAP EXPLAINER
# ==========================================

print("\nCreating SHAP TreeExplainer...")

explainer = shap.TreeExplainer(model)

print("Calculating SHAP values...")

shap_result = explainer(X_explain)


# ==========================================
# 4. SELECT PHISHING CLASS
# ==========================================

# Dataset labels:
# 0 = phishing
# 1 = legitimate

phishing_index = list(model.classes_).index(0)

values = np.asarray(shap_result.values)
base_values = np.asarray(shap_result.base_values)

# Handle SHAP output shapes across versions.
if values.ndim == 3:
    # Shape: samples x features x classes
    phishing_values = values[:, :, phishing_index]

    if base_values.ndim == 2:
        phishing_base = base_values[:, phishing_index]
    elif base_values.ndim == 1 and len(base_values) == len(model.classes_):
        phishing_base = np.repeat(
            base_values[phishing_index],
            len(X_explain)
        )
    else:
        phishing_base = base_values

elif values.ndim == 2:
    # Single-output explanation.
    phishing_values = values

    if base_values.ndim == 0:
        phishing_base = np.repeat(
            float(base_values),
            len(X_explain)
        )
    elif base_values.ndim == 1 and len(base_values) == len(X_explain):
        phishing_base = base_values
    else:
        phishing_base = np.repeat(
            float(base_values.ravel()[0]),
            len(X_explain)
        )

else:
    raise ValueError(
        f"Unexpected SHAP values shape: {values.shape}"
    )

phishing_explanation = shap.Explanation(
    values=phishing_values,
    base_values=phishing_base,
    data=X_explain.values,
    feature_names=X_explain.columns.tolist()
)

print("Phishing SHAP values shape:", phishing_values.shape)


# ==========================================
# 4.1 VERIFY SHAP ADDITIVITY
# ==========================================

print("\nVerifying SHAP additivity...")

# Reconstruct phishing probability using SHAP values
reconstructed_probability = (
    phishing_base + phishing_values.sum(axis=1)
)

# Actual phishing probability from Random Forest
actual_probability = model.predict_proba(
    X_explain
)[:, phishing_index]

# Calculate absolute differences
difference = np.abs(
    reconstructed_probability - actual_probability
)

print(
    "Maximum absolute difference:",
    difference.max()
)

print(
    "Mean absolute difference:",
    difference.mean()
)

TOLERANCE = 1e-5

if np.allclose(
    reconstructed_probability,
    actual_probability,
    atol=TOLERANCE,
    rtol=1e-5
):
    print("SHAP ADDITIVITY: PASSED")
else:
    print("SHAP ADDITIVITY: FAILED")
    print("Investigate before API integration.")



# ==========================================
# 5. GLOBAL SHAP BAR PLOT
# ==========================================

print("\nGenerating global SHAP bar plot...")

plt.figure()

shap.plots.bar(
    phishing_explanation,
    max_display=18,
    show=False
)

plt.title("TRUSTLENS AI - Global SHAP Feature Importance")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "09_SHAP_Global_Bar.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==========================================
# 6. SHAP SUMMARY / BEESWARM
# ==========================================

print("Generating SHAP beeswarm plot...")

plt.figure()

shap.plots.beeswarm(
    phishing_explanation,
    max_display=18,
    show=False
)

plt.title("TRUSTLENS AI - SHAP Summary Plot")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "09_SHAP_Beeswarm.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==========================================
# 7. SHAP IMPORTANCE CSV
# ==========================================

importance = np.abs(phishing_values).mean(axis=0)

importance_df = pd.DataFrame({
    "Feature": X_explain.columns,
    "Mean_Absolute_SHAP": importance
}).sort_values(
    "Mean_Absolute_SHAP",
    ascending=False
)

importance_df.to_csv(
    OUTPUT_DIR / "09_SHAP_Importance.csv",
    index=False
)

print("\nGLOBAL SHAP IMPORTANCE")
print("=" * 60)

print(
    importance_df.to_string(
        index=False,
        float_format="%.6f"
    )
)


# ==========================================
# 8. SELECT INDIVIDUAL EXAMPLES
# ==========================================

# Select one phishing and one legitimate URL
# from the held-out test set.

phishing_positions = np.where(
    y_explain.to_numpy() == 0
)[0]

legitimate_positions = np.where(
    y_explain.to_numpy() == 1
)[0]

if len(phishing_positions) == 0 or len(legitimate_positions) == 0:
    raise ValueError(
        "Both classes are required for individual explanations."
    )

examples = [
    ("Phishing", int(phishing_positions[0])),
    ("Legitimate", int(legitimate_positions[0]))
]


# ==========================================
# 9. INDIVIDUAL WATERFALL PLOTS
# ==========================================

for name, position in examples:

    print(f"Generating {name} waterfall plot...")

    single_explanation = phishing_explanation[position]

    plt.figure()

    shap.plots.waterfall(
        single_explanation,
        max_display=18,
        show=False
    )

    plt.title(
        f"SHAP Explanation - Actual {name} URL"
    )

    plt.tight_layout()

    filename = (
        "09_SHAP_Waterfall_"
        + name.lower()
        + ".png"
    )

    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# ==========================================
# 10. GENERATE RESEARCH REPORT
# ==========================================

report = f"""
# Experiment 09: SHAP Explainability Analysis

**Date:** {date.today()}

## Objective

To interpret the predictions of the TRUSTLENS AI
Random Forest URL phishing detection model using SHAP.

## Experimental Setup

- Model: Random Forest
- Model file: random_forest_hostname_grouped.pkl
- Evaluation data: Hostname-grouped test set
- Test records available: {len(X_test)}
- SHAP sample size: {len(X_explain)}
- Numerical features: {len(X_explain.columns)}
- Explained class: Phishing (label 0)
- SHAP method: TreeExplainer

## Global SHAP Feature Importance

Mean absolute SHAP values were calculated across
the selected test sample.

{importance_df.to_string(index=False, float_format=lambda x: f"{x:.6f}")}

## Generated Artifacts

- 09_SHAP_Global_Bar.png
- 09_SHAP_Beeswarm.png
- 09_SHAP_Waterfall_phishing.png
- 09_SHAP_Waterfall_legitimate.png
- 09_SHAP_Importance.csv

## Interpretation

Positive SHAP contributions increase the model output
for the explained phishing class, while negative
contributions decrease it.

The global ranking represents average contribution
magnitude across the selected sample.

Individual waterfall plots explain individual model
outputs and must not be treated as causal evidence.

## Limitations

- SHAP explanations use a sample of the held-out data.
- Correlated features can share or redistribute
  attribution.
- Model explanations do not establish that a feature
  causes a URL to be malicious.
- External validation remains necessary.

## Status

SHAP calculations and plots generated.
Detailed interpretation pending review.
"""

report_path = (
    RESEARCH_DIR / "09_SHAP_Explainability.md"
)

report_path.write_text(
    report,
    encoding="utf-8"
)

print("\nSHAP EXPERIMENT COMPLETED")
print("Results directory:", OUTPUT_DIR)
print("Research report:", report_path)
