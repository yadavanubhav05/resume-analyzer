from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from models import AnalysisReport
from services import file_parser, gemini_client

router = APIRouter(prefix="/api", tags=["resume"])


@router.post("/analyze", response_model=AnalysisReport)
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(""),
) -> AnalysisReport:
    """Score an uploaded resume against a pasted job description."""
    jd_text = job_description.strip()
    if not jd_text:
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    # Read one byte past the limit so oversize files are rejected without loading them fully.
    data = await resume.read(file_parser.MAX_FILE_SIZE_BYTES + 1)
    try:
        resume_text = file_parser.extract_text(resume.filename, data)
    except file_parser.FileParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        return await gemini_client.analyze(resume_text, jd_text)
    except gemini_client.GeminiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
