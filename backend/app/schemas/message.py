from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class MessageAnalyzeRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=3,
        max_length=5000,
        description="The suspicious message submitted for analysis"
    )

    source: Literal[
        "whatsapp",
        "instagram",
        "facebook",
        "sms",
        "email",
        "other"
    ] = "other"


class IndicatorItem(BaseModel):
    type: str = Field(..., description="Technical identifier of the indicator")
    category: str = Field(..., description="Category: fraud, spam, or behavioural")
    severity: str = Field(..., description="Severity level: critical, high, medium, low")
    reason: str = Field(..., description="Understandable plain-text reason for detection")
    matched_keywords: Optional[List[str]] = Field(default=None, description="Keywords that triggered the match")


class SpamAnalysisResult(BaseModel):
    available: bool = Field(..., description="Whether the ML model was loaded and evaluated")
    fallback_used: bool = Field(..., description="Whether safe fallback was invoked")
    prediction: str = Field(..., description="'spam', 'ham', or 'unavailable'")
    is_spam: bool = Field(..., description="Boolean flag for spam classification")
    decision_score: Optional[float] = Field(default=None, description="Raw distance score to SVM hyperplane")
    threshold: Optional[float] = Field(default=None, description="Tuned decision threshold")
    margin: Optional[float] = Field(default=None, description="Distance from decision threshold")
    model: str = Field(..., description="Name of the machine learning model architecture")
    dataset: str = Field(..., description="Training dataset provenance")
    message: str = Field(..., description="Status summary of ML evaluation")


class FraudAnalysisResult(BaseModel):
    is_fraud_suspected: bool = Field(..., description="Whether deceptive financial or credential theft is detected")
    fraud_risk: str = Field(..., description="Heuristic fraud severity: 'none', 'low', 'moderate', 'high'")
    total_indicators: int = Field(..., description="Count of detected heuristic indicators")
    has_credential_risk: bool = Field(..., description="Presence of OTP or banking impersonation")
    indicators: List[IndicatorItem] = Field(default_factory=list, description="List of detected indicator details")


class MessageAnalysisDetail(BaseModel):
    original_message: str
    processed_message: str
    indicators: List[Dict[str, Any]]
    total_indicators: int
    fraud_indicators_count: int
    fraud_risk: str
    has_credential_risk: bool


class MessageAnalyzeResponse(BaseModel):
    status: str = Field("success", description="API execution status")
    module: str = Field("message_analysis", description="Module identifier")
    source: str = Field(..., description="Submission platform/channel")
    verdict: Literal[
        "Likely genuine",
        "Likely fraudulent or false",
        "Suspicious",
        "Inconclusive"
    ] = Field(..., description="Research-grounded 4-state verification verdict")
    risk_score: float = Field(..., ge=0.0, le=100.0, description="Unified risk score from 0 (safest) to 100 (highest risk)")
    confidence: float = Field(..., ge=0.0, le=100.0, description="System confidence score from 0 to 100%")
    uncertainty: float = Field(..., ge=0.0, le=100.0, description="Measurement uncertainty score from 0 to 100%")
    risk_level: str = Field(..., description="Categorical badge for frontend backwards compatibility")
    distinction_note: str = Field(..., description="Explicit academic distinction between spam and confirmed fraud")
    explanation: str = Field(..., description="Clear human-readable summary of the assessment")
    spam_analysis: SpamAnalysisResult = Field(..., description="TF-IDF + Linear SVM ML spam metrics")
    fraud_analysis: FraudAnalysisResult = Field(..., description="Heuristic fraud and credential indicators")
    analysis: MessageAnalysisDetail = Field(..., description="Legacy detail object preserved for frontend compatibility")
