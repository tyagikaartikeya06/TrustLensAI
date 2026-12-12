import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\trustlens_sms_challenge_100_draft_v1.csv"
df = pd.read_csv(p).fillna("")

checks = {
    "Active URLs": r"https?://|www\.",
    "Email addresses": r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    "Phone-like numbers": r"(?<!\d)(?:\+?\d[\s().-]*){10,13}(?!\d)",
    "Long numeric identifiers": r"(?<!\d)\d{7,}(?!\d)",
    "Credential keywords with visible values": r"(?i)(?:password|passwd|login code|otp)\s*[:=]\s*(?!\[REDACTED\])\S+",
}

print("PRIVACY REVIEW CANDIDATES")
for name, pattern in checks.items():
    matches = df["message_text"].astype(str).str.contains(
        pattern, regex=True, na=False
    )
    print(f"\n{name}: {int(matches.sum())}")
    if matches.any():
        print(df.loc[matches, [
            "challenge_record_id", "source_record_id"
        ]].to_string(index=False))

print("\nPROVENANCE")
print("Source datasets:")
print(df["source_dataset"].value_counts().to_string())
print("\nSource labels:")
print(df["source_label"].value_counts().to_string())
print("\nManual labels:")
print(df["manual_label"].value_counts().to_string())
print("\nMissing provenance fields:")
for col in ["source_dataset", "source_record_id", "source_row_id",
            "source_label", "manual_label", "reviewer_reason"]:
    if col in df.columns:
        print(col, ":", int((df[col].astype(str).str.strip() == "").sum()))

print("\nDuplicate source references:")
print("Source record IDs:", int(df["source_record_id"].duplicated().sum()))
print("Source row IDs:", int(df["source_row_id"].duplicated().sum()))

print("\nAUDIT COMPLETE — review flagged candidates manually.")
