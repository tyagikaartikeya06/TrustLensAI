import pandas as pd
import re

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"
p = folder + r"\ncsu_phishing_challenge_50_redacted_v1.csv"
df = pd.read_csv(p)

# Never include the unredacted original text in the publication file
if "original_message_text" in df.columns:
    df = df.drop(columns=["original_message_text"])

def defang_domains(text):
    text = re.sub(
        r"(?i)\b([a-z0-9-]+)\.([a-z]{2,})(?=[:/\s?#]|$)",
        r"\1[.]\2",
        str(text)
    )
    return text

df["message_text"] = df["message_text"].map(defang_domains)

df.to_csv(p, index=False, encoding="utf-8-sig")

print("Publication rows:", len(df))
print("Contains original_message_text:", "original_message_text" in df.columns)
print("Active HTTP/HTTPS links:",
      df["message_text"].str.contains(r"https?://", case=False, regex=True).sum())
print("Remaining ordinary domain patterns:",
      df["message_text"].str.contains(
          r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b", case=False, regex=True
      ).sum())
print("Publication columns:", df.columns.tolist())
print("\nSample records:")
print(df[["source_message_id", "message_text"]].head(5).to_string(index=False))
