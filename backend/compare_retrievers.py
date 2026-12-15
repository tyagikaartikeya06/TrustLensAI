from app.ml.claim_verification.retriever import retrieve_evidence
from app.ml.claim_verification.bm25_retriever import retrieve_evidence_bm25

tests = [
    (
        "Alexandra Daddario is an actress.",
        ["Alexandra_Daddario"]
    ),
    (
        "A River Runs Through It has lost every nomination.",
        ["A_River_Runs_Through_It_-LRB-film-RRB-"]
    )
]

for claim, titles in tests:
    print("\n" + "=" * 80)
    print("CLAIM:", claim)

    for name, retriever in [
        ("TF-IDF", retrieve_evidence),
        ("BM25", retrieve_evidence_bm25)
    ]:
        print("\n", name)

        results = retriever(claim, titles, top_k=5)

        for rank, item in enumerate(results, start=1):
            print(
                f"Rank {rank} | Score {item['retrieval_score']} "
                f"| Paragraph {item['paragraph_index']}"
            )
            print(item["text"][:300])
