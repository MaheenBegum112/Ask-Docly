from unittest.mock import patch

import fitz
from fastapi.testclient import TestClient

from app.ingestion.pdf_extractor import extract_pdf_pages, format_table_rows
from app.main import app

client = TestClient(app)


def test_format_table_rows_keeps_headers_with_rows():
    table = [
        ["Model", "Accuracy"],
        ["TF-IDF", "78%"],
        ["Hybrid+Rerank", "92%"],
    ]
    formatted = format_table_rows(table)
    assert "Model: TF-IDF | Accuracy: 78%" in formatted
    assert "Model: Hybrid+Rerank | Accuracy: 92%" in formatted


def test_ocr_only_runs_on_low_text_pages():
    doc = fitz.open()
    p1 = doc.new_page()
    p1.insert_text((72, 72), "This page has plenty of selectable text for extraction.")
    doc.new_page()  # p2 is blank -> triggers OCR
    pdf_bytes = doc.tobytes()
    doc.close()

    with patch("app.ingestion.pdf_extractor.ocr_pdf_page", return_value="Scanned text") as mock_ocr:
        pages = extract_pdf_pages(pdf_bytes)

    assert len(pages) == 2
    assert "plenty of selectable text" in pages[0][1]
    assert pages[1][1] == "Scanned text"
    assert mock_ocr.call_count == 1


def test_image_upload_uses_ocr():
    with patch("app.main.ocr_image_bytes", return_value="Notes from whiteboard"):
        res = client.post(
            "/upload",
            headers={"X-Session-Id": "ocr-session"},
            files={"file": ("board.png", b"fake-png-bytes", "image/png")},
        )
    assert res.status_code == 201
    assert res.json()["chunks"] == 1
