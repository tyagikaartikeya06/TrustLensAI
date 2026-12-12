import pandas as pd
import re, html, unicodedata

base = r"C:\TrustLensAI\backend"
folder = base + r"\research\14_Independent_SMS_Challenge_Set"

legit_path = folder + r"\nus_legitimate_challenge_50_redacted_v1.csv"
phish_path = folder + r"\ncsu_phishing_challenge_50_redacted_v1.csv"

legit = pd.read_csv(legit_path)
phish = pd.read_csv(phish_path)

def normalize(value):
    value = html.unescape(str(value))
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", value))

L = pd.DataFrame({
    "challenge_record_id": range(1, len(legit) + 1),
    "challenge_label": "legitimate",
    "message_text": legit["message_text"],
    "source_dataset": legit["source_dataset"],
    "source_record_id": legit["source_record_id"],
    "source_row_id": legit["nus_row_id"],
    "source_label": "unlabelled",
    "manual_label": legit["manual_label"],
    "attack_type": "not_applicable",
    "reviewer_reason": legit["review_reason"],
    "campaign_family_id": "",
    "collection_method": legit["collection_method"],
    "collection_time": legit["collection_time"],
    "privacy_review": legit["privacy_review"]
})

P = pd.DataFrame({
    "challenge_record_id": range(len(L) + 1, len(L) + len(phish) + 1),
    "challenge_label": "phishing",
    "message_text": phish["message_text"],
    "source_dataset": phish["source_name"],
    "source_record_id": phish["source_message_id"],
    "source_row_id": "",
    "source_label": phish["source_label"],
    "manual_label": phish["manual_label"],
    "attack_type": phish["attack_type"],
    "reviewer_reason": phish["reviewer_reason"],
    "campaign_family_id": phish["campaign_family_id"],
    "collection_method": "",
    "collection_time": "",
    "privacy_review": phish["privacy_review"]
})

combined = pd.concat([L, P], ignore_index=True)
combined["normalized_text"] = combined["message_text"].map(normalize)

# Check overlap between the two classes
cross = set(combined.loc[combined.challenge_label == "legitimate", "normalized_text"]) & \
        set(combined.loc[combined.challenge_label == "phishing", "normalized_text"])

# Check overlap against UCI and custom development data
blocked = set()
for path in [
    base + r"\app\ml\datasets\uci_sms\uci_sms_clean.csv",
    base + r"\app\ml\datasets\messages.csv",
    base + r"\app\ml\datasets\messages_v2.csv"
]:
    d = pd.read_csv(path)
    blocked.update(d["message"].dropna().map(normalize))

external_overlap = combined["normalized_text"].isin(blocked).sum()
within_duplicates = combined["normalized_text"].duplicated().sum()

print("Combined records:", len(combined))
print("\nClass distribution:")
print(combined["challenge_label"].value_counts().to_string())
print("\nUnique normalized messages:", combined["normalized_text"].nunique())
print("Within-dataset duplicate records:", within_duplicates)
print("Cross-class duplicate texts:", len(cross))
print("Overlaps with UCI/custom datasets:", int(external_overlap))
print("Missing message texts:", combined["message_text"].isna().sum())
print("Missing manual labels:", combined["manual_label"].isna().sum())

# Save draft without internal audit column
out = folder + r"\trustlens_sms_challenge_100_draft_v1.csv"
combined.drop(columns=["normalized_text"]).to_csv(
    out, index=False, encoding="utf-8-sig"
)

audit = folder + r"\trustlens_sms_challenge_100_audit_v1.csv"
pd.DataFrame([{
    "records": len(combined),
    "legitimate": int((combined.challenge_label == "legitimate").sum()),
    "phishing": int((combined.challenge_label == "phishing").sum()),
    "unique_normalized_messages": combined["normalized_text"].nunique(),
    "within_duplicates": int(within_duplicates),
    "cross_class_duplicates": len(cross),
    "uci_custom_overlaps": int(external_overlap)
}]).to_csv(audit, index=False)

print("\nDraft saved:", out)
print("Audit saved:", audit)
