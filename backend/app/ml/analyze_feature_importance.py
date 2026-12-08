
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import date

from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score
from sklearn.model_selection import GroupShuffleSplit
from urllib.parse import urlsplit


# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[2]

SPLIT_DIR = (
    BASE_DIR / "datasets" / "url_phishing" / "splits"
)

MODEL_DIR = BASE_DIR / "models"
RESEARCH_DIR = PROJECT_ROOT / "research"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESEARCH_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD GROUPED DATA
# --------------------------------------------------

print("Loading hostname-grouped datasets...")

train_df = pd.read_csv(
    SPLIT_DIR / "hostname_train.csv"
)

test_df = pd.read_csv(
    SPLIT_DIR / "hostname_test.csv"
)

X_train = train_df.drop(columns=["label"])
y_train = train_df["label"]

X_test = test_df.drop(columns=["label"])
y_test = test_df["label"]

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Features:", len(X_train.columns))


# --------------------------------------------------
# 3. VERIFY HOSTNAME SEPARATION
# --------------------------------------------------

original_path = (
    BASE_DIR
    / "datasets"
    / "url_phishing"
    / "trustlens_url_features.csv"
)

original_df = pd.read_csv(
    original_path,
    keep_default_na=False
)


def extract_hostname(url):
    try:
        parsed = urlsplit(
            url if "://" in url else "http://" + url
        )
        return (parsed.hostname or "").lower()
    except ValueError:
        return ""


original_df["hostname"] = (
    original_df["URL"].apply(extract_hostname)
)

X_original = original_df.drop(
    columns=["URL", "hostname", "label", "TLD"]
)

y_original = original_df["label"]

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(
        X_original,
        y_original,
        groups=original_df["hostname"]
    )
)

train_hosts = set(
    original_df.iloc[train_idx]["hostname"]
)

test_hosts = set(
    original_df.iloc[test_idx]["hostname"]
)

overlap = train_hosts.intersection(test_hosts)

print("\nHOSTNAME LEAKAGE CHECK")
print("Hostname overlap:", len(overlap))

assert len(overlap) == 0, "Hostname leakage detected!"

assert len(X_original.columns) == len(X_train.columns)
assert list(X_original.columns) == list(X_train.columns)


# --------------------------------------------------
# 4. TRAIN RANDOM FOREST
# --------------------------------------------------

print("\nTraining hostname-grouped Random Forest...")

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

model_path = MODEL_DIR / "random_forest_hostname_grouped.pkl"
joblib.dump(model, model_path)

print("Model saved:", model_path)


# --------------------------------------------------
# 5. IMPURITY-BASED FEATURE IMPORTANCE
# --------------------------------------------------

print("\nCalculating impurity-based importance...")

impurity_importance = model.feature_importances_


# --------------------------------------------------
# 6. PERMUTATION IMPORTANCE
# --------------------------------------------------

# Label 0 = phishing.
# Average precision is calculated using phishing
# as the positive class.

def phishing_average_precision(estimator, X, y):

    phishing_index = list(estimator.classes_).index(0)

    probabilities = estimator.predict_proba(X)[
        :, phishing_index
    ]

    actual_phishing = (y == 0).astype(int)

    return average_precision_score(
        actual_phishing,
        probabilities
    )


print("\nCalculating permutation importance...")
print("This may take a few minutes.")

permutation_result = permutation_importance(
    model,
    X_test,
    y_test,
    scoring=phishing_average_precision,
    n_repeats=5,
    random_state=42,
    n_jobs=-1,
    max_samples=10000
)


# --------------------------------------------------
# 7. COMBINE RESULTS
# --------------------------------------------------

results_df = pd.DataFrame({
    "Feature": X_train.columns,
    "Impurity_Importance": impurity_importance,
    "Permutation_Mean": permutation_result.importances_mean,
    "Permutation_Std": permutation_result.importances_std
})

results_df = results_df.sort_values(
    "Permutation_Mean",
    ascending=False
).reset_index(drop=True)

csv_path = RESEARCH_DIR / "07_Feature_Importance.csv"

results_df.to_csv(csv_path, index=False)

print("\nFEATURE IMPORTANCE RESULTS")
print("=" * 75)

print(
    results_df.to_string(
        index=False,
        float_format="%.6f"
    )
)


# --------------------------------------------------
# 8. GENERATE TWO CHARTS
# --------------------------------------------------

def create_importance_chart(
    dataframe,
    column,
    title,
    filename
):

    plot_df = dataframe.nlargest(
        15,
        column
    ).sort_values(column)

    plt.figure(figsize=(11, 7))

    plt.barh(
        plot_df["Feature"],
        plot_df[column]
    )

    plt.xlabel("Importance")
    plt.ylabel("URL Features")
    plt.title(title)

    plt.tight_layout()

    chart_path = RESEARCH_DIR / filename

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Chart saved:", chart_path)


create_importance_chart(
    results_df,
    "Permutation_Mean",
    "URL Feature Importance - Permutation",
    "07_Permutation_Importance.png"
)

create_importance_chart(
    results_df,
    "Impurity_Importance",
    "URL Feature Importance - Random Forest",
    "07_Impurity_Importance.png"
)


# --------------------------------------------------
# 9. GENERATE RESEARCH REPORT
# --------------------------------------------------

top_features = results_df.head(15)

report = f"""
# Experiment 07: URL Feature Importance Analysis

**Date:** {date.today()}

## Objective

To identify the contribution of URL lexical features
to the Random Forest phishing detection model.

## Experimental Setup

- Dataset: TRUSTLENS AI URL feature dataset
- Total original records: {len(original_df)}
- Training records: {len(X_train)}
- Testing records: {len(X_test)}
- Number of features: {len(X_train.columns)}
- Model: Random Forest
- Number of estimators: 200
- Class weight: Balanced
- Random state: 42
- Evaluation: Hostname-grouped split
- Hostname overlap: {len(overlap)}

## Feature Importance Methods

### 1. Impurity-Based Importance

Measures the contribution of each feature to the
splits made by the Random Forest decision trees.

### 2. Permutation Importance

Measures the reduction in phishing Average Precision
when a feature is randomly shuffled on the held-out
hostname-grouped test set.

Permutation importance is the primary ranking used
in this experiment.

## Top 15 Features

{top_features.to_string(index=False, float_format=lambda x: f"{x:.6f}")}

## Generated Artifacts

- 07_Feature_Importance.csv
- 07_Permutation_Importance.png
- 07_Impurity_Importance.png
- models/random_forest_hostname_grouped.pkl

## Interpretation Notes

Features with larger positive permutation importance
contribute more to phishing Average Precision on this
test sample.

Near-zero values indicate limited measurable
contribution under this experiment.

Negative values can occur because of sampling
variation, feature interactions, or noise.

Impurity-based importance can be biased toward
features with more possible split points.

## Limitations

- Permutation importance was calculated using
  10,000 test samples per repeat.
- Five permutation repeats were used.
- Correlated features can share or mask importance.
- Feature importance does not establish causation.
- External-dataset validation remains necessary.
- This analysis does not replace SHAP explanations.

## Status

Completed computational experiment.
Interpretation pending review of the generated results.
"""

report_path = RESEARCH_DIR / "07_Feature_Importance.md"

report_path.write_text(
    report,
    encoding="utf-8"
)

print("\nRESEARCH REPORT SAVED:", report_path)

print("\nFEATURE IMPORTANCE ANALYSIS COMPLETED.")
