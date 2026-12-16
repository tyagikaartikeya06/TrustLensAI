from pydantic import BaseModel, Field


class ClaimVerifyRequest(BaseModel):
    claim: str = Field(
        min_length=5,
        max_length=2000,
        description="Claim submitted for evidence-based verification"
    )

    article_titles: list[str] = Field(
        min_length=1,
        max_length=20,
        description="FEVER Wikipedia article titles used for evidence retrieval"
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Maximum number of evidence passages"
    )


class EvidenceDetail(BaseModel):
    passage_number: int
    article: str | None = None
    paragraph_index: int | None = None
    text: str


class ClaimVerifyResponse(BaseModel):
    status: str
    module: str
    claim: str
    verdict: str
    explanation: str
    evidence_used: list[int]
    evidence_details: list[EvidenceDetail]
