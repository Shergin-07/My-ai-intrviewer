from __future__ import annotations

import io
from typing import Tuple

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class ResumeServiceError(ValueError):
    pass


def validate_resume(file_name: str, file_bytes: bytes, max_mb: int = 5) -> Tuple[bool, str]:
    if not file_name.lower().endswith(".pdf"):
        return False, "Unsupported file type. Please upload a PDF file."
    if not file_bytes:
        return False, "The uploaded PDF is empty."
    if len(file_bytes) > max_mb * 1024 * 1024:
        return False, f"PDF exceeds the {max_mb} MB maximum file size."
    if not file_bytes.startswith(b"%PDF"):
        return False, "The file is not a valid PDF."
    return True, "PDF file is valid."


def extract_pdf_text(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(file_bytes), strict=False)
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise ResumeServiceError(
                    "This PDF is encrypted. Upload an unlocked PDF."
                ) from exc
            if reader.is_encrypted:
                raise ResumeServiceError(
                    "This PDF is password-protected. Upload an unlocked PDF."
                )
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages)
        usable = " ".join(text.split())
        if len(usable) < 40:
            raise ResumeServiceError(
                "No usable text was found. This may be a scanned/image-only PDF."
            )
        return usable
    except ResumeServiceError:
        raise
    except (PdfReadError, Exception) as exc:
        raise ResumeServiceError(
            "The PDF could not be opened. It may be corrupted or damaged."
        ) from exc
