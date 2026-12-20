from typing import Literal

from pydantic import BaseModel, Field


class PingGeminiResponse(BaseModel):
    model: str
    prompt: str
    response: str


FitTier = Literal["Strong fit", "Good fit", "Moderate fit", "Weak fit"]


class GeminiAnalysis(BaseModel):
    """Shape of the JSON Gemini is asked to return."""

    score: int = Field(ge=0, le=100)
    summary: str
    missing_keywords: list[str] = []
    skill_gaps: list[str] = []
    phrasing_suggestions: list[str] = []
    formatting_notes: list[str] = []


class AnalysisReport(GeminiAnalysis):
    """Report returned to the client; tier is derived from score server-side."""

    tier: FitTier
