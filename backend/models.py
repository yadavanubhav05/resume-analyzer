from pydantic import BaseModel


class PingGeminiResponse(BaseModel):
    model: str
    prompt: str
    response: str
