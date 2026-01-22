from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime, timezone

# ============ REQUEST MODELS ============

class DetectionRequest(BaseModel):
    """Request for text/email analysis"""
    text: str = ""
    url: str = ""
    headers: Optional[Dict[str, str]] = None


class MessageRequest(BaseModel):
    """Request for message analysis"""
    content: str
    mode: str = "general"


class URLRequest(BaseModel):
    """Request for URL analysis"""
    url: str


class WhatsAppRequest(BaseModel):
    """Request for WhatsApp message analysis"""
    content: str


class SMSRequest(BaseModel):
    """Request for SMS analysis"""
    content: str


# ============ RESPONSE MODELS ============

class DetectionResponse(BaseModel):
    """
    Production-grade response format for phishing detection.
    3-Phase adversarial system output.
    """
    verdict: str = Field(
        description="SAFE | SUSPICIOUS | PHISHING"
    )
    confidence: int = Field(
        ge=0, le=100,
        description="Confidence percentage (0-100)"
    )
    attack_score: float = Field(
        ge=0.0, le=1.0,
        description="Phase 1 attack score (0-1)"
    )
    legitimacy_score: float = Field(
        ge=0.0, le=1.0,
        description="Phase 2 legitimacy score (0-1)"
    )
    reasoning: List[str] = Field(
        description="Explainable reasoning list"
    )
    recommended_action: str = Field(
        description="SAFE_TO_PROCEED | VERIFY_SENDER | DO_NOT_CLICK"
    )
    recommendation: str = Field(
        default="",
        description="Detailed recommendation based on verdict"
    )
    suggestion: str = Field(
        default="",
        description="Actionable suggestion for the user"
    )
    prevention: List[str] = Field(
        default_factory=list,
        description="Prevention tips to avoid similar attacks"
    )
    correct_result: str = Field(
        default="",
        description="What the correct action/result should be"
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Analysis timestamp"
    )


# ============ LEGACY SUPPORT (for compatibility) ============

class EngineResult(BaseModel):
    """Individual engine result (legacy format)"""
    engine_name: str
    risk_score: float = Field(ge=0, le=100)
    findings: List[str]
    confidence: float = Field(ge=0, le=1)
    timeline: List[str] = []


class LegacyDetectionResponse(BaseModel):
    """Legacy response format for backward compatibility"""
    risk_score: int = Field(ge=0, le=100)
    verdict: str
    mode: str
    engine_results: List[EngineResult]
    summary: Dict[str, Any]
    recommendations: List[str]
    timeline: List[str] = []
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
