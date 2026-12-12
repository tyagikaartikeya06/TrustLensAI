import pandas as pd
import re, html, unicodedata

base = r"C:\TrustLensAI\backend"
folder = base + r"\research\14_Independent_SMS_Challenge_Set"

def normalize(value):
    value = html.unescape(str(value))
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", value))

nus = pd.read_csv(folder + r"\nus_sms_extracted_all_v1.csv")
sources = [
    pd.read_csv(base + r"\app\ml\datasets\uci_sms\uci_sms_clean.csv"),
    pd.read_csv(base + r"\app\ml\datasets\messages.csv"),
    pd.read_csv(base + r"\app\ml\datasets\messages_v2.csv")
]

blocked = set()
for df in sources:
    blocked.update(df["message"].dropna().map(normalize))

nus["normalized_text"] = nus["message_text"].fillna("").map(normalize)
nus = nus[nus["normalized_text"] != ""].copy()

before = len(nus)
nus = nus.drop_duplicates("normalized_text", keep="first")
unique_count = len(nus)

overlap_mask = nus["normalized_text"].isin(blocked)
overlap_count = int(overlap_mask.sum())
clean = nus.loc[~overlap_mask].drop(columns=["normalized_text"]).copy()

output = folder + r"\nus_sms_nonoverlap_unique_v1.csv"
clean.to_csv(output, index=False, encoding="utf-8-sig")

print("Original NUS rows:", before)
print("Unique normalized NUS messages:", unique_count)
print("Overlapping unique messages excluded:", overlap_count)
print("Remaining non-overlapping messages:", len(clean))
print("Saved:", output)
