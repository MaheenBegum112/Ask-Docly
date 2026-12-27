import io
import fitz
from PIL import Image
import pytesseract


def ocr_image_bytes(image_bytes: bytes) -> str:
    """Run Tesseract OCR on raw image bytes."""
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            return (pytesseract.image_to_string(img) or "").strip()
    except pytesseract.TesseractNotFoundError:
        return ""


def ocr_pdf_page(page: fitz.Page) -> str:
    """Render a PDF page to an image and run Tesseract OCR."""
    pix = page.get_pixmap(dpi=200)
    return ocr_image_bytes(pix.tobytes("png"))
