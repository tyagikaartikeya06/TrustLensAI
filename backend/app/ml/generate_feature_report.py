
import pandas as pd
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[2]

RESEARCH_DIR = PROJECT_ROOT / "research"

csv_path = RESEARCH_DIR / "07_Feature_Importance.csv"

df = pd.read_csv(csv_path)

top_features = df.head(15)

report = f"""
# Experiment 07: URL Feature Importance Analysis

**Date:** {date.today()}

## Objective

Identify the contribution of URL lexical features
to the Random Forest phishing detection model.

## Experimental Setup

- Dataset records: 235,370
- Training records: 187,856
- Testing records: 47,514
- Features: 18
- Model: Random Forest
- Estimators: 200
- Random state: 42
- Evaluation: Hostname-grouped
- Hostname overlap: 0

## Feature Importance Methods

1. Impurity-based importance.
2. Permutation importance using phishing Average Precision.

Permutation importance was calculated with
10,000 test samples and five repeats.

## Feature Importance Results

{top_features.to_string(index=False, float_format=lambda x: f"{x:.6f}")}

## Generated Artifacts

- 07_Feature_Importance.csv
- 07_Permutation_Importance.png
- 07_Impurity_Importance.png

## Observations

IsHTTPS had the highest permutation importance,
followed by DomainLength and
NoOfOtherSpecialCharsInURL.

Several features had importance values close to zero
or slightly negative.

Impurity-based and permutation-based rankings differed,
indicating that split-based importance alone should
not determine feature selection.

## Limitations

- Single hostname-grouped test split.
- Five permutation repeats.
- Permutation calculated on a 10,000-sample subset.
- Correlated features may influence rankings.
- External-dataset validation remains necessary.

## Status

Feature importance calculations completed.
Interpretation subject to further validation.
"""

output_path = RESEARCH_DIR / "07_Feature_Importance.md"

output_path.write_text(report, encoding="utf-8")

print("Research report generated successfully:")
print(output_path)
