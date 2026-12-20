from fastapi import APIRouter, HTTPException

import database
from models import AnalysisRecord, AnalysisSummary

HISTORY_LIMIT = 50

router = APIRouter(prefix="/api", tags=["analyses"])


@router.get("/analyses", response_model=list[AnalysisSummary])
def list_analyses() -> list[AnalysisSummary]:
    """Most recent analyses, newest first."""
    try:
        return database.list_analyses(limit=HISTORY_LIMIT)
    except database.DatabaseError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/analyses/{analysis_id}", response_model=AnalysisRecord)
def get_analysis(analysis_id: int) -> AnalysisRecord:
    try:
        record = database.get_analysis(analysis_id)
    except database.DatabaseError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if record is None:
        raise HTTPException(status_code=404, detail=f"Analysis {analysis_id} not found.")
    return record
