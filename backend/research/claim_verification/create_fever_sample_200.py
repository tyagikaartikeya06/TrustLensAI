import json
import pandas as pd
from pathlib import Path

BASE = Path("backend/app/ml/datasets/claim_verification")
OUTPUT = Path("backend/research/claim_verification/fever_cached_sample_200.csv")

df = pd.read_parquet(BASE / "fever_labelled_dev.parquet")

with open(BASE / "wikipedia_cache/articles.jsonl", encoding="utf-8") as f:
    articles = [json.loads(line) for line in f if line.strip()]

cached = set()
for article in articles:
    for key in ["resolved_title", "original_title", "requested_title"]:
        title = str(article.get(key, "")).replace("_", " ").casefold().strip()
        if title:
            cached.add(title)

df["wiki_title"] = (
    df["evidence_wiki_url"].fillna("").astype(str)
    .str.replace("_", " ").str.casefold().str.strip()
)

matched = df[df["wiki_title"].isin(cached)].copy()

unique = (
    matched.groupby(["id", "label", "claim"])["evidence_wiki_url"]
    .agg(lambda values: sorted(set(str(v) for v in values if str(v).strip())))
    .reset_index(name="article_titles")
)

unique["article_titles"] = unique["article_titles"].apply(
    lambda titles: json.dumps(titles)
)

supports = unique[unique["label"] == "SUPPORTS"].sample(
    n=100, random_state=42
)
refutes = unique[unique["label"] == "REFUTES"].sample(
    n=100, random_state=42
)

sample = pd.concat([supports, refutes]).sample(
    frac=1, random_state=42
).reset_index(drop=True)

sample.to_csv(OUTPUT, index=False)

print("Sample created:", OUTPUT)
print("Total claims:", len(sample))
print("\nLabel distribution:")
print(sample["label"].value_counts())
print("\nUnique IDs:", sample["id"].nunique())
print("Average cached article titles:", round(
    sample["article_titles"].apply(lambda x: len(json.loads(x))).mean(), 2
))
