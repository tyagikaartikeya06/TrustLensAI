import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\trustlens_sms_challenge_100_draft_v1.csv"
df = pd.read_csv(p)

def redact(text, source_id):
    text = str(text)

    if source_id == 52162:
        text = re.sub(r"Rom88|R66888", "[REDACTED]", text)
        text = re.sub(r"3,975,720[.]88", "[REDACTED]", text)

    elif source_id == 54270:
        text = re.sub(r"Rom88|R66888", "[REDACTED]", text)
        text = re.sub(r"3,883,257[.]57", "[REDACTED]", text)

    elif source_id == 44603:
        text = re.sub(r"Rm81yD", "[REDACTED]", text)
        text = re.sub(r"3,956,025[.]63", "[REDACTED]", text)

    # Parcel and tracking references
    if source_id == 1667:
        text = re.sub(r"US648964e", "[TRACKING_REDACTED]", text)
    elif source_id == 3884:
        text = re.sub(r"903461742CA", "[TRACKING_REDACTED]", text)
    elif source_id == 13628:
        text = re.sub(r"GBR0783K4TRV", "[TRACKING_REDACTED]", text)
    elif source_id == 14368:
        text = re.sub(r"Au66#abcd6Qr", "[TRACKING_REDACTED]", text)
    elif source_id == 4930:
        text = re.sub(r"US98367441RR", "[TRACKING_REDACTED]", text)

    return text

mask = df["challenge_label"] == "phishing"

df.loc[mask, "message_text"] = df.loc[mask].apply(
    lambda row: redact(row["message_text"], int(row["source_record_id"])),
    axis=1
)

df.to_csv(p, index=False, encoding="utf-8-sig")

print("Updated publication draft.")
print("\nSelected redacted records:")
for sid in [52162, 54270, 44603, 1667, 3884, 13628, 14368, 4930]:
    row = df[(df["challenge_label"] == "phishing") &
             (df["source_record_id"] == sid)]
    if not row.empty:
        print(sid, "|", row.iloc[0]["message_text"])

print("\nTotal records:", len(df))
