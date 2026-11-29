
from fastapi import APIRouter

from app.schemas.url import URLAnalyzeRequest
from app.services.url_detector import analyze_url

router = APIRouter(prefix="/urls")


@router.post("/analyze")
def analyze_url_endpoint(request: URLAnalyzeRequest):

    result = analyze_url(request.url)

    if result["total_indicators"] >= 2:
        risk_level = "elevated"
    elif result["total_indicators"] == 1:
        risk_level = "caution"
    else:
        risk_level = "no_known_indicators_detected"

    return {
        "status": "success",
        "module": "url_analysis",
        "risk_level": risk_level,
        "analysis": result
    }
