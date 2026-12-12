import pandas as pd

p = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set\trustlens_sms_challenge_100_draft_v1.csv"
df = pd.read_csv(p, dtype=str).fillna("")

mask = df["challenge_record_id"] == "83"

df.loc[mask, "message_text"] = (
    df.loc[mask, "message_text"]
    .str.replace("AE62973657", "[TRACKING_REDACTED]", regex=False)
    .str.replace("0[.]69", "0.69", regex=False)
)

df.to_csv(p, index=False, encoding="utf-8-sig")

print(df.loc[mask, ["challenge_record_id", "message_text"]].to_string(index=False))
