"""Extract attachments from email parts and optionally extract text from PDFs."""

import os
from pathlib import Path

from .config import ATTACHMENTS_DIR


def save_attachment(email_id: int, filename: str, content_type: str, payload: bytes) -> tuple[str, int, str | None]:
    """Save attachment to disk and extract text if PDF.

    Returns (file_path, size, extracted_text).
    """
    dest_dir = ATTACHMENTS_DIR / str(email_id)
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize filename
    safe_name = "".join(c for c in filename if c.isalnum() or c in ".-_ ()").strip()
    if not safe_name:
        safe_name = "attachment"

    dest_path = dest_dir / safe_name
    # Handle duplicate filenames
    counter = 1
    while dest_path.exists():
        stem = Path(safe_name).stem
        suffix = Path(safe_name).suffix
        dest_path = dest_dir / f"{stem}_{counter}{suffix}"
        counter += 1

    dest_path.write_bytes(payload)
    size = len(payload)

    extracted_text = None
    if content_type and "pdf" in content_type.lower():
        extracted_text = extract_pdf_text(dest_path)

    return str(dest_path), size, extracted_text


def extract_pdf_text(pdf_path: Path) -> str | None:
    """Extract text from a PDF file using pdfplumber."""
    try:
        import pdfplumber
        texts = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages[:50]:  # Limit to 50 pages
                text = page.extract_text()
                if text:
                    texts.append(text)
        return "\n".join(texts) if texts else None
    except Exception:
        return None
