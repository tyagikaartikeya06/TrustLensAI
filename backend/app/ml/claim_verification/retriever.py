from pathlib import Path
import json
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CACHE_PATH = (
    Path(__file__).resolve().parents[1]
    / "datasets"
    / "claim_verification"
    / "wikipedia_cache"
    / "articles.jsonl"
)


def load_cached_articles():
    articles = {}

    with open(CACHE_PATH, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                article = json.loads(line)
                articles[article["original_title"]] = article

    return articles


def retrieve_evidence(claim, article_titles, top_k=3):
    articles = load_cached_articles()
    passages = []

    for title in article_titles:
        article = articles.get(title)

        if not article:
            continue

        in_external_links = False

        for index, paragraph in enumerate(
            article.get("extract", "").splitlines()
        ):
            paragraph = paragraph.strip()

            if re.match(
                r"^==+\s*External links\s*==+$",
                paragraph,
                re.IGNORECASE
            ):
                in_external_links = True
                continue

            if in_external_links:
                continue

            if len(paragraph.split()) < 10:
                continue

            passages.append({
                "article": title,
                "resolved_title": article.get("resolved_title"),
                "paragraph_index": index,
                "text": paragraph
            })

    if not passages:
        return []

    texts = [item["text"] for item in passages]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform(texts + [claim])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()

    ranked_indices = scores.argsort()[::-1][:top_k]
    results = []

    for index in ranked_indices:
        if scores[index] <= 0:
            continue

        result = passages[index].copy()
        result["retrieval_score"] = round(float(scores[index]), 4)
        results.append(result)

    return results
