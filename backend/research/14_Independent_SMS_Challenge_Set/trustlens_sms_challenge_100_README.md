# TRUSTLENS AI — SMS Challenge Dataset v1.0

## 1. Dataset Overview

This dataset is a manually reviewed, balanced challenge set designed to evaluate SMS phishing and legitimate-message classification in the TRUSTLENS AI project.

- Total records: 100
- Legitimate messages: 50
- Phishing messages: 50
- Unique messages: 100
- Duplicate messages: 0

This is a controlled evaluation challenge set, not a representative sample of real-world SMS traffic.

## 2. Data Sources

### 2.1 NUS SMS Corpus

- Source: NUS SMS Corpus
- Release: 9 March 2015
- Publication: Tao Chen and Min-Yen Kan (2013), "Creating a Live, Public Short Message Service Corpus: The NUS SMS Corpus", Language Resources and Evaluation, 47(2), 299–355.
- Selected records: 50
- Challenge label: legitimate
- Original source label: unlabelled

These messages were manually assessed as ordinary legitimate messages based on their text. They are not independently verified ground-truth benign messages.

The selection was made from a manually reviewed candidate sheet. The first 50 accepted legitimate examples in review order were selected. This is a convenience selection, not a random sample of the complete NUS corpus.

The NUS corpus was obtained through a public GitHub mirror. Users should consult the original corpus documentation and publication for usage and attribution requirements.

### 2.2 NCSU SMS Phishing Dataset

- Source: NCSU SMS Phishing dataset
- Research publication: Nahapetyan et al. (2024), IEEE Symposium on Security and Privacy.
- Selected records: 50
- Challenge label: phishing
- Source label: phishing_dataset

The selected records were drawn from three manually reviewed inventories:

| Category | Records |
|---|---:|
| Banking impersonation | 15 |
| Delivery impersonation and fee scams | 25 |
| Credential phishing | 10 |
| Total | 50 |

All 50 selected records were verified against their corresponding final review inventories.

The numeric source_message_id values are identifiers from the project's intermediate NCSU review inventories. They are not the hexadecimal messageID values in the raw NCSU CSV.

The source dataset's phishing flag is not independent proof that every message resulted in a confirmed fraud incident.

## 3. Label Definitions

- legitimate: Manually assessed as an ordinary legitimate message.
- phishing: Manually assessed as a phishing or scam message.

The source_label and manual_label fields are deliberately kept separate.

The source label describes the source dataset's classification or labelling status. The manual label describes the assessment used in this challenge set.

## 4. Data Processing and Privacy

Processing included:

- Exact and normalized duplicate checks.
- Overlap checks against the UCI SMS dataset and the project's custom development messages.
- Manual review of selected messages.
- Redaction of identified personal names, credentials, login codes, tracking references and other sensitive identifiers.
- Defanging of URLs to prevent accidental activation.
- Privacy pattern checks for active links, email addresses and phone-like numbers.

The original source files were retained separately.

Automated privacy checks do not guarantee that every possible personal or identifying detail has been removed. Manual inspection remains necessary before public release.

## 5. Dataset Columns

- challenge_record_id: Unique challenge-set record identifier.
- challenge_label: Final challenge classification.
- message_text: Privacy-reviewed SMS text.
- source_dataset: Name of the source dataset.
- source_record_id: Source identifier retained in the combined dataset.
- source_row_id: Extracted NUS source-row reference, where available.
- source_label: Original source-label description.
- manual_label: Manually assigned challenge label.
- attack_type: Phishing category, where applicable.
- reviewer_reason: Reason supporting the manual assessment.
- campaign_family_id: Provisional campaign grouping, where available.
- collection_method: Source collection method, where available.
- collection_time: Source collection-time information, where available.
- privacy_review: Privacy-processing status.
- source_message_id: Internal NCSU review-inventory identifier, where applicable.
- source_inventory: Source review category or corpus identifier.

## 6. Validation Results

- Total records: 100
- Unique challenge IDs: 100
- Unique messages: 100
- Legitimate records: 50
- Phishing records: 50
- Missing message texts: 0
- Missing manual labels: 0
- NCSU source references populated: 50
- NUS source-row references retained: 50

NCSU record-level provenance audit: 50 of 50 selected records matched their respective final review inventories.

## 7. Limitations

1. The dataset is small and intentionally balanced.
2. The class distribution does not represent real-world phishing prevalence.
3. The NUS legitimate examples are manually text-assessed, not independently verified benign messages.
4. NCSU phishing flags and manual assessments should not be interpreted as confirmed incident outcomes.
5. Selection of the NUS examples was based on review order, not random sampling.
6. Manual labels may contain reviewer error.
7. Privacy transformations may alter some original message details.
8. Performance on this challenge set should not be interpreted as proof of generalization to all SMS traffic.

## 8. Recommended Evaluation Use

Use this dataset as an independent, controlled challenge set.

Do not use these 100 records for model training or threshold tuning if they are being used for final evaluation.

Report per-class precision, recall and F1-score, macro-F1, confusion matrix and false-positive/false-negative examples.

Document the decision threshold and any preprocessing applied during evaluation.

## 9. Project

TRUSTLENS AI  
An Explainable, Evidence-Grounded Framework for Phishing, Digital Fraud and Misinformation Assessment.

Dataset version: 1.0  
Status: Prepared for final review; not yet independently certified as ground truth.
