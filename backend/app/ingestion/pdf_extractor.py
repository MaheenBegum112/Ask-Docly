import fitz  # PyMuPDF


def extract_pdf_pages(file_bytes: bytes) -> list[tuple[int, str]]:
    """Extract text page by page from PDF bytes. Returns (1-based page_num, text)."""
    pages: list[tuple[int, str]] = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for idx, page in enumerate(doc):
            text = page.get_text("text") or ""
            pages.append((idx + 1, text.strip()))
    return pages
