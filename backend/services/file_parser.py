"""Extract raw text from uploaded resume files (PDF or Markdown)."""

import io
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

ALLOWED_EXTENSIONS = {".pdf", ".md"}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


class FileParseError(Exception):
    """Raised when an uploaded file is invalid or its text cannot be extracted."""


def extract_text(filename: str, data: bytes) -> str:
    """Validate the upload and return its text content."""
    extension = Path(filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise FileParseError("Unsupported file type. Please upload a .pdf or .md resume.")
    if not data:
        raise FileParseError("The uploaded file is empty.")
    if len(data) > MAX_FILE_SIZE_BYTES:
        raise FileParseError("File is too large. The maximum size is 5 MB.")

    text = _extract_pdf(data) if extension == ".pdf" else _extract_markdown(data)
    text = text.strip()
    if not text:
        raise FileParseError(
            "No text could be extracted from the resume. "
            "If it is a scanned PDF, try a text-based PDF or Markdown file."
        )
    return text


def _extract_pdf(data: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except (PdfReadError, ValueError) as exc:
        raise FileParseError("The PDF could not be read. It may be corrupted or encrypted.") from exc


def _extract_markdown(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise FileParseError("The Markdown file must be UTF-8 encoded text.") from exc
