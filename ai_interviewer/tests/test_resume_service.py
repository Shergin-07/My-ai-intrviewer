from io import BytesIO

import pytest
from pypdf import PdfWriter

from ai_interviewer.services.resume_service import (
    ResumeServiceError,
    extract_pdf_text,
    validate_resume,
)


def make_pdf(text: str) -> bytes:
    from pypdf import PdfReader

    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    try:
        from pypdf.generic import AnnotationDictionary
    except ImportError:
        pass
    # Text-only pages cannot be inserted through pypdf without a font,
    # so this helper is used with validate and known parser error tests.
    stream = BytesIO()
    writer.write(stream)
    return stream.getvalue()


def test_pdf_extension_validation():
    valid, _ = validate_resume("resume.pdf", b"%PDF-1.4 test", 5)
    assert valid


def test_rejects_non_pdf_and_oversized_files():
    assert not validate_resume("resume.txt", b"test", 5)[0]
    assert not validate_resume("resume.pdf", b"x" * (6 * 1024 * 1024), 5)[0]


def test_image_only_pdf_style_is_rejected():
    pdf_bytes = make_pdf("")
    with pytest.raises(ResumeServiceError):
        extract_pdf_text(pdf_bytes)
