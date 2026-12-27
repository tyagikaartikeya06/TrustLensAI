import json
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"

VALID_LABELS = {"SUPPORTS", "REFUTES", "NOT ENOUGH INFO"}


def verify_claim_v2(claim, evidence_passages):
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
            f"PASSAGE {i}\n"
            f"ARTICLE: {item.get('resolved_title', item.get('article', 'Unknown'))}\n"
            f"TEXT: {item['text']}\n"
        )

    prompt = f"""
You are a strict evidence-based fact verification system.

CLAIM:
{claim}

EVIDENCE:
{chr(10).join(evidence_blocks)}

Evaluate the claim against the evidence.

Before deciding, check:
1. Whether the subject/entity is the same.
2. Whether the relationship or property is exactly the same.
3. Whether dates, years, numbers and locations match.
4. Whether geographical directions such as east, west, north and south match.
5. Whether the entity type matches, such as song, building, person or organisation.
6. Whether the passage explicitly supports or contradicts the claim.
7. Whether the evidence is merely related background information.

VERDICT RULES:
- SUPPORTS: Evidence directly establishes the claim.
- REFUTES: Evidence directly establishes a contradiction.
- NOT ENOUGH INFO: Neither direct support nor contradiction is established.

Important:
- A passage about the same subject is not automatically supporting evidence.
- If the passage states a different year or date, consider REFUTES.
- If the passage states an incompatible location or direction, consider REFUTES.
- If the passage identifies an entity as a different type, consider REFUTES.
- Do not assume missing facts.
- Do not invent facts or citations.
- Cite only passages that directly establish the verdict.
- For NOT ENOUGH INFO, evidence_used must be [].

Return only valid JSON:
{{
  "label": "SUPPORTS",
  "explanation": "Brief evidence-based explanation.",
  "evidence_used": [1]
}}
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0}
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

    if label == "NOT ENOUGH INFO":
        evidence_used = []

    evidence_details = [
        {
            "passage_number": i,
            "article": evidence_passages[i - 1].get(
                "resolved_title",
                evidence_passages[i - 1].get("article")
            ),
            "paragraph_index": evidence_passages[i - 1].get(
                "paragraph_index"
            ),
            "text": evidence_passages[i - 1]["text"]
        }
        for i in evidence_used
    ]

    return {
        "label": label,
        "explanation": str(result.get("explanation", "")),
        "evidence_used": evidence_used,
        "evidence_details": evidence_details
    }
