"""Thin wrapper around the Gemini API. All prompt construction lives here."""

import os

import google.generativeai as genai

DEFAULT_MODEL = "gemini-2.5-flash"

PING_PROMPT = "Reply with one short, friendly sentence confirming you received this message."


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


async def ping() -> str:
    """Send a hardcoded prompt to Gemini and return the text reply."""
    model = _get_model()
    try:
        result = await model.generate_content_async(PING_PROMPT)
        text = result.text
    except Exception as exc:  # SDK raises a variety of error types
        raise GeminiError(f"Gemini API call failed: {exc}") from exc
    if not text:
        raise GeminiError("Gemini API returned an empty response.")
    return text.strip()
