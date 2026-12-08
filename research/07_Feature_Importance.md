
# Experiment 07: URL Feature Importance Analysis

**Date:** 2026-12-09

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

                   Feature  Impurity_Importance  Permutation_Mean  Permutation_Std
                   IsHTTPS             0.396851          0.138183         0.001862
              DomainLength             0.068208          0.063773         0.002543
NoOfOtherSpecialCharsInURL             0.117981          0.050588         0.001263
             NoOfSubDomain             0.067638          0.034827         0.001752
                 URLLength             0.077599          0.024286         0.000569
          NoOfLettersInURL             0.040417          0.002466         0.000130
     SpacialCharRatioInURL             0.013950         -0.000002         0.000076
                 TLDLength             0.014203         -0.000026         0.000106
           NoOfDegitsInURL             0.103164         -0.000050         0.000166
          LetterRatioInURL             0.029895         -0.000130         0.000136
                IsDomainIP             0.000001         -0.000178         0.000000
        NoOfObfuscatedChar             0.000000         -0.000178         0.000000
            HasObfuscation             0.000000         -0.000178         0.000000
          ObfuscationRatio             0.000000         -0.000178         0.000000
           NoOfEqualsInURL             0.000915         -0.000211         0.000082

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
