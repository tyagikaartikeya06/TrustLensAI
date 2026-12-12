import pandas as pd
import re
import unicodedata

folder = r"C:\TrustLensAI\backend\research\14_Independent_SMS_Challenge_Set"

draft = pd.read_csv(
    folder + r"\trustlens_sms_challenge_100_draft_v1.csv",
    dtype=str
).fillna("")

source = pd.read_csv(
    folder + r"\ncsu_phishing_messages.csv",
    dtype=str
).fillna("")

def normalize(text):
    text = unicodedata.normalize("NFKC", str(text)).casefold()
    return " ".join(re.findall(r"\w+", text))

source["normalized"] = source["message"].map(normalize)

phishing = draft[draft["challenge_label"] == "phishing"]

print("Checking", len(phishing), "selected phishing messages\n")

for _, row in phishing.iterrows():
    target = normalize(row["message_text"])
    matches = source[source["normalized"] == target]

    print(
        "Challenge:", row["challenge_record_id"],
        "| Internal ID:", row["source_record_id"],
        "| Exact normalized matches:", len(matches)
    )

    if len(matches):
        print("Original messageID:", matches.iloc[0]["messageID"])
    else:
        print("No exact match — requires separate investigation.")
