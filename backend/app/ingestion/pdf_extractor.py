import fitz  # PyMuPDF

from app.ingestion.ocr import ocr_pdf_page

MIN_TEXT_LENGTH_FOR_NO_OCR = 30


def format_table_rows(table_data: list[list[str | None]]) -> str:
    """Format extracted table rows so each row keeps its column headers."""
    if not table_data or len(table_data) < 2:
        return ""

    headers = [str(h or "").strip() or f"Col{i+1}" for i, h in enumerate(table_data[0])]
    lines: list[str] = []
    for row in table_data[1:]:
        pairs = []
        for header, cell in zip(headers, row):
            val = str(cell or "").strip()
            if val:
                pairs.append(f"{header}: {val}")
        if pairs:
            lines.append(" | ".join(pairs))
    return "\n".join(lines)


def extract_pdf_pages(file_bytes: bytes) -> list[tuple[int, str]]:
    """Extract text, tables, and OCR (only for low-text pages) from PDF bytes."""
    pages: list[tuple[int, str]] = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for idx, page in enumerate(doc):
            text = (page.get_text("text") or "").strip()
            if len(text) < MIN_TEXT_LENGTH_FOR_NO_OCR:
                ocr_text = ocr_pdf_page(page)
                if ocr_text:
                    text = f"{text}\n{ocr_text}".strip() if text else ocr_text

            table_blocks: list[str] = []
            try:
                tables = page.find_tables()
                for tbl in tables.tables:
                    formatted = format_table_rows(tbl.extract())
                    if formatted:
                        table_blocks.append(formatted)
            except Exception:
                pass

            if table_blocks:
                tables_str = "\n".join(table_blocks)
                text = f"{text}\n\n{tables_str}".strip() if text else tables_str

            pages.append((idx + 1, text))
    return pages
