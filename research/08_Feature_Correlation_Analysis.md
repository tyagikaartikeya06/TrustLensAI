
# Experiment 08: URL Feature Correlation Analysis

**Date:** 2026-12-09

## Objective

To investigate relationships and potential redundancy
among numerical URL features used by TRUSTLENS AI.

## Dataset

- Total records: 235370
- Numerical features analysed: 18
- Label column excluded from feature correlation.
- TLD categorical column excluded.

## Methodology

Two correlation methods were used:

1. Pearson correlation: measures linear relationships.
2. Spearman correlation: measures monotonic relationships
   using ranked values.

A Pearson absolute correlation threshold of
0.8 was used to identify highly correlated pairs.

## Highly Correlated Feature Pairs

       Feature_1                  Feature_2  Pearson_Correlation  Spearman_Correlation
       URLLength           NoOfLettersInURL               0.9560                0.9564
LetterRatioInURL            DegitRatioInURL              -0.8389               -0.5214
       URLLength            NoOfDegitsInURL               0.8363                0.4529
 NoOfDegitsInURL NoOfOtherSpecialCharsInURL               0.8191                0.5548
 NoOfEqualsInURL NoOfOtherSpecialCharsInURL               0.8068                0.2516
 NoOfDegitsInURL            NoOfEqualsInURL               0.8053                0.3095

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

## Experimental Findings and Conclusion

Six feature pairs exceeded the absolute Pearson correlation threshold of 0.80.

The strongest positive relationship was observed between URLLength and NoOfLettersInURL (r = 0.9560). A strong negative relationship was observed between LetterRatioInURL and DegitRatioInURL (r = -0.8389).

Differences between Pearson and Spearman coefficients indicate that some feature relationships may not be adequately described by linear correlation alone.

These findings suggest potential redundancy among selected URL lexical features. However, no features were removed at this stage. All 18 numerical features will be retained for the initial SHAP explainability experiment to examine their individual and combined contributions.

**Conclusion:** Correlation analysis provides useful evidence for interpreting feature importance but does not independently justify feature elimination.