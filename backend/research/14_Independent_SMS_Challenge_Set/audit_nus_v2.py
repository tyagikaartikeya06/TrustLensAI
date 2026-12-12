import pandas as pd
import re, html, unicodedata

base = r"C:\TrustLensAI\backend"
folder = base + r"\research\14_Independent_SMS_Challenge_Set"

def normalize(value):
    value = html.unescape(str(value))
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", value))

nus = pd.read_csv(folder + r"\nus_sms_extracted_all_v1.csv")
print("Verified source rows:", len(nus))

nus.insert(0, "nus_row_id", range(1, len(nus) + 1))
nus["normalized_text"] = nus["message_text"].fillna("").map(normalize)

sources = [
    pd.read_csv(base + r"\app\ml\datasets\uci_sms\uci_sms_clean.csv"),
    pd.read_csv(base + r"\app\ml\datasets\messages.csv"),
    pd.read_csv(base + r"\app\ml\datasets\messages_v2.csv")
]

blocked = set()
for df in sources:
    blocked.update(df["message"].dropna().map(normalize))

nonempty = nus[nus["normalized_text"] != ""].copy()
unique = nonempty.drop_duplicates("normalized_text", keep="first")
overlap = unique["normalized_text"].isin(blocked)
clean = unique.loc[~overlap].drop(columns=["normalized_text"]).copy()

out = folder + r"\nus_sms_nonoverlap_unique_v2.csv"
clean.to_csv(out, index=False, encoding="utf-8-sig")

print("Non-empty source records:", len(nonempty))
print("Unique normalized messages:", len(unique))
print("Overlapping unique messages excluded:", int(overlap.sum()))
print("Remaining independent messages:", len(clean))
print("Unique generated row IDs:", clean["nus_row_id"].nunique())
print("Original source IDs retained:", clean["source_record_id"].nunique())
print("Saved:", out)
