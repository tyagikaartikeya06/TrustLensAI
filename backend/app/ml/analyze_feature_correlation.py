
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

from pathlib import Path
from datetime import date


# ==========================================
# 1. PATH CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[2]

DATASET_PATH = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

RESEARCH_DIR = PROJECT_ROOT / "research"
RESEARCH_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD DATASET
# ==========================================

print("Loading TRUSTLENS AI dataset...")

df = pd.read_csv(
    DATASET_PATH,
    keep_default_na=False
)

print("Dataset shape:", df.shape)


# ==========================================
# 3. SELECT NUMERICAL FEATURES
# ==========================================

excluded_columns = [
    "URL",
    "TLD",
    "label"
]

feature_df = df.drop(
    columns=excluded_columns
)

feature_df = feature_df.select_dtypes(
    include=np.number
)

print("Numerical features:", len(feature_df.columns))


# ==========================================
# 4. PEARSON CORRELATION
# ==========================================

print("\nCalculating Pearson correlation...")

pearson_corr = feature_df.corr(
    method="pearson"
)

pearson_path = (
    RESEARCH_DIR / "08_Pearson_Correlation.csv"
)

pearson_corr.to_csv(pearson_path)


# ==========================================
# 5. SPEARMAN CORRELATION
# ==========================================

print("Calculating Spearman correlation...")

spearman_corr = feature_df.corr(
    method="spearman"
)

spearman_path = (
    RESEARCH_DIR / "08_Spearman_Correlation.csv"
)

spearman_corr.to_csv(spearman_path)


# ==========================================
# 6. IDENTIFY HIGHLY CORRELATED PAIRS
# ==========================================

print("\nIdentifying highly correlated pairs...")

threshold = 0.80

high_pairs = []

columns = pearson_corr.columns

for i in range(len(columns)):
    for j in range(i + 1, len(columns)):

        pearson_value = pearson_corr.iloc[i, j]
        spearman_value = spearman_corr.iloc[i, j]

        if abs(pearson_value) >= threshold:

            high_pairs.append({
                "Feature_1": columns[i],
                "Feature_2": columns[j],
                "Pearson_Correlation": pearson_value,
                "Spearman_Correlation": spearman_value
            })

high_pairs_df = pd.DataFrame(high_pairs)

if not high_pairs_df.empty:
    high_pairs_df = high_pairs_df.sort_values(
        by="Pearson_Correlation",
        key=lambda x: x.abs(),
        ascending=False
    )

pairs_path = (
    RESEARCH_DIR / "08_High_Correlation_Pairs.csv"
)

high_pairs_df.to_csv(pairs_path, index=False)

print("High-correlation pairs:", len(high_pairs_df))


# ==========================================
# 7. GENERATE CORRELATION HEATMAP
# ==========================================

print("\nGenerating correlation heatmap...")

fig, ax = plt.subplots(figsize=(17, 14))

image = ax.imshow(
    pearson_corr.values,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

ax.set_xticks(range(len(columns)))
ax.set_yticks(range(len(columns)))

ax.set_xticklabels(
    columns,
    rotation=90,
    fontsize=8
)

ax.set_yticklabels(
    columns,
    fontsize=8
)

ax.set_title(
    "TRUSTLENS AI - Pearson Feature Correlation Heatmap",
    fontsize=14
)

colorbar = fig.colorbar(image, ax=ax)
colorbar.set_label("Pearson Correlation")

plt.tight_layout()

heatmap_path = (
    RESEARCH_DIR / "08_Correlation_Heatmap.png"
)

plt.savefig(
    heatmap_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==========================================
# 8. GENERATE RESEARCH REPORT
# ==========================================

pairs_text = (
    high_pairs_df.to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    )
    if not high_pairs_df.empty
    else "No feature pairs exceeded the threshold."
)

report = f"""
# Experiment 08: URL Feature Correlation Analysis

**Date:** {date.today()}

## Objective

To investigate relationships and potential redundancy
among numerical URL features used by TRUSTLENS AI.

## Dataset

- Total records: {len(df)}
- Numerical features analysed: {len(feature_df.columns)}
- Label column excluded from feature correlation.
- TLD categorical column excluded.

## Methodology

Two correlation methods were used:

1. Pearson correlation: measures linear relationships.
2. Spearman correlation: measures monotonic relationships
   using ranked values.

A Pearson absolute correlation threshold of
{threshold} was used to identify highly correlated pairs.

## Highly Correlated Feature Pairs

{pairs_text}

## Generated Artifacts

- 08_Pearson_Correlation.csv
- 08_Spearman_Correlation.csv
- 08_Correlation_Heatmap.png
- 08_High_Correlation_Pairs.csv

## Interpretation

High correlation may indicate overlapping information
between features.

Correlation does not establish causation and does not
automatically justify removing a feature.

Pearson and Spearman results should be interpreted
together, particularly where relationships are
non-linear or affected by outliers.

## Limitations

- Correlation does not measure causal relationships.
- Pairwise correlation may not capture complex
  multivariate dependencies.
- Feature importance and predictive performance
  must also be considered before feature selection.

## Status

Correlation calculations completed.
Detailed interpretation pending result review.
"""

report_path = (
    RESEARCH_DIR / "08_Feature_Correlation_Analysis.md"
)

report_path.write_text(
    report,
    encoding="utf-8"
)


# ==========================================
# 9. DISPLAY SUMMARY
# ==========================================

print("\n" + "=" * 65)
print("CORRELATION ANALYSIS COMPLETED")
print("=" * 65)

print("\nHIGHLY CORRELATED PAIRS:")

if high_pairs_df.empty:
    print("No pairs found above the threshold.")
else:
    print(
        high_pairs_df.to_string(
            index=False,
            float_format="%.4f"
        )
    )

print("\nFILES GENERATED:")
print(pearson_path)
print(spearman_path)
print(pairs_path)
print(heatmap_path)
print(report_path)
