from fastapi import APIRouter, HTTPException

from models import PingGeminiResponse
from services import gemini_client

router = APIRouter(prefix="/api", tags=["gemini"])


@router.get("/ping-gemini", response_model=PingGeminiResponse)
async def ping_gemini() -> PingGeminiResponse:
    """Smoke test: confirm the backend can reach the Gemini API."""
    try:
        reply = await gemini_client.ping()
    except gemini_client.GeminiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return PingGeminiResponse(
        model=gemini_client.get_model_name(),
        prompt=gemini_client.PING_PROMPT,
        response=reply,
    )
