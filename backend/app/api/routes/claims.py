import requests
from fastapi import APIRouter, HTTPException

from app.schemas.claim import (
    ClaimVerifyRequest,
    ClaimVerifyResponse
)
from app.ml.claim_verification.bm25_retriever import (
    retrieve_evidence_bm25
)
from app.ml.claim_verification.claim_verifier import verify_claim

router = APIRouter(prefix="/claims")


@router.post("/verify", response_model=ClaimVerifyResponse)
def verify_claim_endpoint(request: ClaimVerifyRequest):

    try:
        evidence = retrieve_evidence_bm25(
            claim=request.claim,
            article_titles=request.article_titles,
            top_k=request.top_k
        )

        result = verify_claim(
            claim=request.claim,
            evidence_passages=evidence
        )

        return ClaimVerifyResponse(
            status="success",
            module="claim_verification",
            claim=request.claim,
            verdict=result["label"],
            explanation=result["explanation"],
            evidence_used=result["evidence_used"],
            evidence_details=result["evidence_details"]
        )

    except requests.RequestException as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Claim verification model unavailable: {exc}"
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Claim verification failed: {exc}"
        )


