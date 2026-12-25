import re

from rank_bm25 import BM25Okapi

from app.ml.claim_verification.retriever import load_cached_articles


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve_evidence_bm25(claim, article_titles, top_k=5):
    articles = load_cached_articles()
    passages = []

    for title in article_titles:
        normalized_title = title.replace("_", " ").casefold()
        article = next(
            (
                item for cached_title, item in articles.items()
                if cached_title.replace("_", " ").casefold() == normalized_title
            ),
            None
        )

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

    tokenized_passages = [
        tokenize(item["text"]) for item in passages
    ]

    query_tokens = tokenize(claim)

    if not query_tokens:
        return []

    bm25 = BM25Okapi(tokenized_passages)
    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:top_k]

    results = []

    for index in ranked_indices:
        if scores[index] <= 0:
            continue

        result = passages[index].copy()
        result["retrieval_score"] = round(float(scores[index]), 4)
        results.append(result)

    return results
