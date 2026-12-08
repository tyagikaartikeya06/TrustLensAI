
from fastapi import APIRouter, HTTPException

from app.schemas.url import URLAnalyzeRequest
from app.services.url_detector import analyze_url

router = APIRouter(prefix="/urls")


@router.post("/analyze")
def analyze_url_endpoint(request: URLAnalyzeRequest):

    try:
        result = analyze_url(request.url)

        return {
            "status": "success",
            "module": "url_analysis",

            "url_details": {
                "original_url": result["original_url"],
                "hostname": result["hostname"]
            },

            "heuristic_assessment": {
                "total_indicators": result["total_indicators"],
                "indicators": result["indicators"]
            },

            "ml_assessment": result["ml_assessment"]
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during URL analysis."
        )
