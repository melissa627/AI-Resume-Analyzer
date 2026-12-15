import re
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


class EmptyResumeError(ValueError):
    """Raised when no text can be extracted (e.g. a scanned/image-only PDF)."""


def extract_text(source: str | Path | bytes) -> str:
    """Extract text from a PDF given a file path or raw bytes."""
    stream = BytesIO(source) if isinstance(source, bytes) else str(source)
    reader = PdfReader(stream)
    pages = [page.extract_text() or "" for page in reader.pages]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(pages)).strip()
    if not text:
        raise EmptyResumeError(
            "No text found in the PDF. It may be a scanned image; OCR is not supported yet."
        )
    return text
