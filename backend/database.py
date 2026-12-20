"""SQLite storage for analysis runs. Schema is created on startup."""

import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from models import AnalysisRecord, AnalysisReport, AnalysisSummary

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "resume_analyzer.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    resume_filename TEXT NOT NULL,
    resume_text TEXT NOT NULL,
    job_description TEXT NOT NULL,
    score INTEGER NOT NULL,
    tier TEXT NOT NULL,
    report_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON analyses (created_at);
"""


class DatabaseError(Exception):
    """Raised when an analysis cannot be stored or read."""


def get_db_path() -> Path:
    return Path(os.getenv("DATABASE_PATH", DEFAULT_DB_PATH))


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the database file and tables if they don't exist."""
    with closing(_connect()) as conn:
        conn.executescript(SCHEMA)


def save_analysis(
    resume_filename: str,
    resume_text: str,
    job_description: str,
    report: AnalysisReport,
) -> AnalysisRecord:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with closing(_connect()) as conn, conn:
            cursor = conn.execute(
                """
                INSERT INTO analyses
                    (created_at, resume_filename, resume_text, job_description,
                     score, tier, report_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    created_at,
                    resume_filename,
                    resume_text,
                    job_description,
                    report.score,
                    report.tier,
                    report.model_dump_json(),
                ),
            )
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to save analysis: {exc}") from exc
    return AnalysisRecord(
        **report.model_dump(),
        id=cursor.lastrowid,
        created_at=created_at,
        resume_filename=resume_filename,
        job_description=job_description,
    )


def list_analyses(limit: int = 50) -> list[AnalysisSummary]:
    """Return the most recent analyses, newest first."""
    try:
        with closing(_connect()) as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, resume_filename, score, tier
                FROM analyses ORDER BY created_at DESC, id DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to load analyses: {exc}") from exc
    return [AnalysisSummary(**dict(row)) for row in rows]


def get_analysis(analysis_id: int) -> AnalysisRecord | None:
    try:
        with closing(_connect()) as conn:
            row = conn.execute(
                """
                SELECT id, created_at, resume_filename, job_description, report_json
                FROM analyses WHERE id = ?
                """,
                (analysis_id,),
            ).fetchone()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to load analysis: {exc}") from exc
    if row is None:
        return None
    return AnalysisRecord(
        **json.loads(row["report_json"]),
        id=row["id"],
        created_at=row["created_at"],
        resume_filename=row["resume_filename"],
        job_description=row["job_description"],
    )
