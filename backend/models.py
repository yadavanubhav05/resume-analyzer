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


class AnalysisSummary(BaseModel):
    """One row in the analysis history list."""

    id: int
    created_at: str  # ISO 8601, UTC
    resume_filename: str
    score: int
    tier: FitTier


class AnalysisRecord(AnalysisReport):
    """A stored analysis: the full report plus what it was generated from."""

    id: int
    created_at: str  # ISO 8601, UTC
    resume_filename: str
    job_description: str
