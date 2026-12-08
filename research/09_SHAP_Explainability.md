
# Experiment 09: SHAP Explainability Analysis

**Date:** 2026-12-09

## Objective

To interpret the predictions of the TRUSTLENS AI
Random Forest URL phishing detection model using SHAP.

## Experimental Setup

- Model: Random Forest
- Model file: random_forest_hostname_grouped.pkl
- Evaluation data: Hostname-grouped test set
- Test records available: 47514
- SHAP sample size: 500
- Numerical features: 18
- Explained class: Phishing (label 0)
- SHAP method: TreeExplainer

## Global SHAP Feature Importance

Mean absolute SHAP values were calculated across
the selected test sample.

                   Feature  Mean_Absolute_SHAP
                   IsHTTPS            0.216192
NoOfOtherSpecialCharsInURL            0.106139
                 URLLength            0.068487
           NoOfDegitsInURL            0.055009
           DegitRatioInURL            0.036033
              DomainLength            0.034133
          NoOfLettersInURL            0.032823
             NoOfSubDomain            0.031407
          LetterRatioInURL            0.019878
     SpacialCharRatioInURL            0.013715
                 TLDLength            0.008970
            NoOfQMarkInURL            0.001478
           NoOfEqualsInURL            0.001088
        NoOfAmpersandInURL            0.000080
                IsDomainIP            0.000003
            HasObfuscation            0.000001
          ObfuscationRatio            0.000000
        NoOfObfuscatedChar            0.000000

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

## SHAP Additivity Verification

The SHAP additivity property was verified by comparing the reconstructed phishing probability with the actual probability produced by the Random Forest model.

**Verification results:**

- Maximum absolute difference: 1.1102230246251565e-14
- Mean absolute difference: 2.2570413420186507e-15
- Numerical tolerance: 1e-5
- Verification status: PASSED

The reconstructed output closely matched the model's actual phishing probability across all 500 sampled records.

This confirms the numerical consistency of the generated SHAP explanations for the evaluated sample.

## Experiment Conclusion

SHAP explainability calculations, global feature analysis, individual waterfall visualizations and additivity verification were completed successfully.
