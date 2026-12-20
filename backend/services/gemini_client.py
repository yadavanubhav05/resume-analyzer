"""Thin wrapper around the Gemini API. All prompt construction lives here."""

import os

import google.generativeai as genai
from pydantic import ValidationError

from models import AnalysisReport, FitTier, GeminiAnalysis

DEFAULT_MODEL = "gemini-2.5-flash"

PING_PROMPT = "Reply with one short, friendly sentence confirming you received this message."

ANALYSIS_PROMPT = """You are an expert technical recruiter and resume coach.
Compare the RESUME against the JOB DESCRIPTION and assess how well the candidate fits the role.

Return ONLY a JSON object with exactly these keys:
- "score": integer 0-100, how well the resume matches the job description
  (85+ strong, 70-84 good, 40-69 moderate, below 40 weak)
- "summary": 2-3 sentences explaining the score
- "missing_keywords": important keywords/technologies from the job description absent from the resume
- "skill_gaps": skills or experience the role requires that the resume does not demonstrate
- "phrasing_suggestions": specific rewrites or improvements to resume bullet points
- "formatting_notes": suggestions about resume structure, length, or formatting

Each list item must be a short, concrete, actionable string. Use an empty list if nothing applies.

=== JOB DESCRIPTION ===
{jd_text}

=== RESUME ===
{resume_text}
"""


class GeminiError(Exception):
    """Raised when the Gemini API cannot be reached or returns an unusable response."""


def get_model_name() -> str:
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL)


def _get_model() -> genai.GenerativeModel:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise GeminiError("GEMINI_API_KEY is not set. Add it to backend/.env.")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(get_model_name())


async def _generate(prompt: str, **kwargs) -> str:
    model = _get_model()
    try:
        result = await model.generate_content_async(prompt, **kwargs)
        text = result.text
    except Exception as exc:  # SDK raises a variety of error types
        raise GeminiError(f"Gemini API call failed: {exc}") from exc
    if not text:
        raise GeminiError("Gemini API returned an empty response.")
    return text.strip()


async def ping() -> str:
    """Send a hardcoded prompt to Gemini and return the text reply."""
    return await _generate(PING_PROMPT)


def tier_for_score(score: int) -> FitTier:
    if score >= 85:
        return "Strong fit"
    if score >= 70:
        return "Good fit"
    if score >= 40:
        return "Moderate fit"
    return "Weak fit"


async def analyze(resume_text: str, jd_text: str) -> AnalysisReport:
    """Ask Gemini to score the resume against the job description."""
    prompt = ANALYSIS_PROMPT.format(resume_text=resume_text, jd_text=jd_text)
    raw = await _generate(
        prompt,
        generation_config={"response_mime_type": "application/json"},
    )
    try:
        analysis = GeminiAnalysis.model_validate_json(raw)
    except ValidationError as exc:
        raise GeminiError("Gemini returned an analysis in an unexpected format.") from exc
    return AnalysisReport(**analysis.model_dump(), tier=tier_for_score(analysis.score))
