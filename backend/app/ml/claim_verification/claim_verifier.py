import json
import requests
from app.ml.claim_verification.evidence_guard import (
    validate_claim_entities,
    detect_birthplace_conflict
)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"

VALID_LABELS = {"SUPPORTS", "REFUTES", "NOT ENOUGH INFO"}


def verify_claim(claim, evidence_passages):
    if not evidence_passages:
        return {
            "label": "NOT ENOUGH INFO",
            "explanation": "No evidence passages were available.",
            "evidence_used": [],
            "evidence_details": []
        }

    evidence_blocks = []

    for i, item in enumerate(evidence_passages, start=1):
        evidence_blocks.append(
            f"""
PASSAGE NUMBER: {i}
ARTICLE: {item.get('resolved_title', item.get('article', 'Unknown'))}
PARAGRAPH NUMBER: {item.get('paragraph_index', 'Unknown')}
RETRIEVAL SCORE: {item.get('retrieval_score', 'Unavailable')}
TEXT: {item['text']}
"""
        )

    evidence_text = "\n".join(evidence_blocks)

    prompt = f"""
You are a careful fact-checking assistant.

Verify the claim using ONLY the supplied evidence.

CLAIM:
{claim}

EVIDENCE PASSAGES:
{evidence_text}

VERDICT DEFINITIONS:
- SUPPORTS: At least one passage directly supports the claim.
- REFUTES: At least one passage directly contradicts the claim.
- NOT ENOUGH INFO: The passages do not establish whether the claim is true or false.

STRICT RULES:
1. Background information is not automatically evidence.
2. A passage must directly justify the verdict to be cited.
3. Do not cite a passage merely because it mentions the same subject.
4. For REFUTES, identify the specific contradiction.
5. For SUPPORTS, identify the specific supporting fact.
6. If the evidence is inconclusive, return NOT ENOUGH INFO.
7. Never invent passage numbers.
8. Use only the passage numbers supplied above.
9. If the verdict is NOT ENOUGH INFO, evidence_used must be an empty list.
10. Cite only the minimum passage numbers necessary to justify the verdict.
11. Do not cite background passages that add no necessary proof.
12. Prefer one directly conclusive passage over multiple indirectly relevant passages.
13. Examine every passage before selecting citations.
14. When a passage explicitly states the claim or its decisive fact, prefer it over passages containing only background information.
15. Do not cite a passage merely because it describes the person's interests, education, intentions, or related activities.
16. Retrieval score indicates relevance, not proof. Never use a high score alone as justification.
17. Ensure every cited passage independently contributes necessary evidence to the verdict.

Return only valid JSON:
{{
    "label": "SUPPORTS, REFUTES, or NOT ENOUGH INFO",
    "explanation": "Short explanation based only on the evidence.",
    "evidence_used": []
}}

The evidence_used values must be passage numbers, not paragraph numbers.
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )
    response.raise_for_status()

    result = json.loads(response.json()["response"])

    label = str(result.get("label", "")).upper().strip()

    if label not in VALID_LABELS:
        raise ValueError(f"Invalid verification label: {label}")

    evidence_used = result.get("evidence_used", [])

    if not isinstance(evidence_used, list):
        evidence_used = []

    evidence_used = list(dict.fromkeys(
        i for i in evidence_used
        if type(i) is int and 1 <= i <= len(evidence_passages)
    ))

    explanation = str(result.get("explanation", ""))

    # Check every retrieved passage for an explicit birthplace contradiction,
    # even when the language model abstains or provides no citations.
    birthplace_match = next(
        (
            (index, country)
            for index, item in enumerate(evidence_passages, start=1)
            if (country := detect_birthplace_conflict(claim, item["text"]))
        ),
        None
    )

    if birthplace_match:
        passage_number, birthplace = birthplace_match
        label = "REFUTES"
        evidence_used = [passage_number]
        explanation = (
            "The claim states a different birthplace, while the retrieved "
            "evidence explicitly identifies the person as "
            + birthplace.title()
            + "-born."
        )

    elif label in {"SUPPORTS", "REFUTES"} and evidence_used:
        cited_texts = [
            evidence_passages[i - 1]["text"]
            for i in evidence_used
        ]

        is_grounded, missing_terms = validate_claim_entities(
            claim, cited_texts
        )

        if not is_grounded:
            label = "NOT ENOUGH INFO"
            evidence_used = []
            explanation = (
                "The cited evidence does not contain these key claim terms: "
                + ", ".join(missing_terms)
                + ". The verdict was withheld because the evidence "
                  "could not be adequately grounded."
            )

    if label == "NOT ENOUGH INFO":
        evidence_used = []

    evidence_details = [
        {
            "passage_number": i,
            "article": evidence_passages[i - 1].get("resolved_title") or evidence_passages[i - 1].get("article"),
            "paragraph_index": evidence_passages[i - 1].get(
                "paragraph_index"
            ),
            "text": evidence_passages[i - 1]["text"]
        }
        for i in evidence_used
    ]

    return {
        "label": label,
        "explanation": explanation,
        "evidence_used": evidence_used,
        "evidence_details": evidence_details
    }




