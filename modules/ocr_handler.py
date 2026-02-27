"""
ocr_handler.py
Member 2 — OCR + File Handler
Extracts text from .txt, .pdf, and image files (.jpg/.png).
"""

import io
from typing import Tuple

# ── PDF ──────────────────────────────────────────────────────────────────────
try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    try:
        import pypdf as PyPDF2
        PYPDF2_AVAILABLE = True
    except ImportError:
        PYPDF2_AVAILABLE = False

# ── OCR ──────────────────────────────────────────────────────────────────────
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


def extract_from_txt(file_bytes: bytes) -> str:
    """Decode plain text file."""
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            return file_bytes.decode(enc)
        except UnicodeDecodeError:
            continue
    return file_bytes.decode("utf-8", errors="replace")


def extract_from_pdf(file_bytes: bytes) -> str:
    """Extract text from all pages of a PDF."""
    if not PYPDF2_AVAILABLE:
        raise RuntimeError(
            "PyPDF2 not installed. Run: pip install PyPDF2"
        )
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages)


def extract_from_image(file_bytes: bytes) -> str:
    """Run Tesseract OCR on an image and return extracted text."""
    if not OCR_AVAILABLE:
        raise RuntimeError(
            "pytesseract / Pillow not installed.\n"
            "Run: pip install pytesseract Pillow\n"
            "Also install Tesseract binary: https://github.com/UB-Mannheim/tesseract/wiki"
        )
    image = Image.open(io.BytesIO(file_bytes))
    # Enhance for better OCR accuracy
    image = image.convert("RGB")
    text = pytesseract.image_to_string(image, lang="eng")
    return text


def extract_text(uploaded_file) -> Tuple[str, str]:
    """
    Universal entry point for Streamlit uploaded files.

    Args:
        uploaded_file: Streamlit UploadedFile object

    Returns:
        (extracted_text, method_used)
    """
    file_bytes = uploaded_file.read()
    name = uploaded_file.name.lower()

    if name.endswith(".txt"):
        text = extract_from_txt(file_bytes)
        method = "Plain Text Reader"

    elif name.endswith(".pdf"):
        text = extract_from_pdf(file_bytes)
        method = "PDF Text Extractor (PyPDF2)"

    elif name.endswith((".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp")):
        text = extract_from_image(file_bytes)
        method = "OCR (Tesseract)"

    else:
        raise ValueError(f"Unsupported file type: {uploaded_file.name}")

    return text.strip(), method


def is_ocr_available() -> bool:
    return OCR_AVAILABLE


def is_pdf_available() -> bool:
    return PYPDF2_AVAILABLE
