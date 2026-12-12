import pandas as pd
import re
import html
import unicodedata

base = r"C:\TrustLensAI\backend"
research = base + r"\research\14_Independent_SMS_Challenge_Set"

nus = pd.read_csv(research + r"\nus_sms_extracted_all_v1.csv")
sources = {
    "UCI": pd.read_csv(base + r"\app\ml\datasets\uci_sms\uci_sms_clean.csv"),
    "Custom_1": pd.read_csv(base + r"\app\ml\datasets\messages.csv"),
    "Custom_2": pd.read_csv(base + r"\app\ml\datasets\messages_v2.csv")
}

def normalize(value):
    value = html.unescape(str(value))
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", value))

nus_exact = set(nus["message_text"].fillna("").astype(str).str.strip())
nus_norm = set(nus["message_text"].fillna("").map(normalize))

print("NUS records:", len(nus))
print("NUS normalized unique messages:", len(nus_norm))

for name, df in sources.items():
    col = "message" if "message" in df.columns else df.columns[0]
    values = df[col].fillna("").astype(str).str.strip()
    exact = set(values)
    normalized = set(values.map(normalize))

    print(f"\n--- {name} ---")
    print("Source records:", len(df))
    print("Exact overlapping messages:", len(nus_exact & exact))
    print("Normalized overlapping messages:", len(nus_norm & normalized))
