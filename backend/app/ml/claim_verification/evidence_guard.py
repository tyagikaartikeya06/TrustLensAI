import re

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "is", "was", "were",
    "are", "has", "have", "had", "on", "in", "at", "to", "of",
    "for", "from", "by", "with", "through", "into", "as", "it"
}

COUNTRY_DEMONYMS = {
    "china": ["chinese"],
    "canada": ["canadian"],
    "india": ["indian"],
    "america": ["american"],
    "united states": ["american"],
    "france": ["french"],
    "germany": ["german"],
    "italy": ["italian"],
    "australia": ["australian"],
    "britain": ["british"],
    "united kingdom": ["british"],
    "japan": ["japanese"],
    "russia": ["russian"],
    "spain": ["spanish"]
}

def extract_named_terms(text):
    words = re.findall(r"\b[A-Z][a-zA-Z0-9'-]*\b", text)
    return {
        word.lower() for word in words
        if word.lower() not in STOPWORDS
    }

def validate_claim_entities(claim, cited_passages):
    claim_terms = extract_named_terms(claim)
    if not claim_terms:
        return True, []

    evidence_text = " ".join(cited_passages).lower()
    missing_terms = [
        term for term in claim_terms if term not in evidence_text
    ]
    return not missing_terms, missing_terms

def detect_birthplace_conflict(claim, evidence):
    claim_lower = claim.lower()
    evidence_lower = evidence.lower()

    claimed_country = None

    for country in COUNTRY_DEMONYMS:
        pattern = r"\bborn\s+in\s+" + re.escape(country) + r"\b"
        if re.search(pattern, claim_lower):
            claimed_country = country
            break

    if not claimed_country:
        return None

    for country, demonyms in COUNTRY_DEMONYMS.items():
        for demonym in demonyms:
            pattern = r"\b" + re.escape(demonym) + r"-born\b"
            if re.search(pattern, evidence_lower) and country != claimed_country:
                return country

    return None
