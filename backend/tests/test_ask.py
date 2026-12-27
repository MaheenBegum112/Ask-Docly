from unittest.mock import patch

import fitz
from fastapi.testclient import TestClient

from app.main import app
from app.models import Citation

client = TestClient(app)


def _make_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_ask_refuses_when_no_documents():
    res = client.post(
        "/ask",
        headers={"X-Session-Id": "empty-session"},
        json={"question": "What is backpropagation?"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["refused"] is True
    assert data["answer"] == "That isn't covered in these notes."
    assert data["citations"] == []


def test_ask_returns_grounded_answer_with_verified_citations(monkeypatch):
    monkeypatch.setattr("app.main.settings.retrieval_mode", "bm25")
    pdf_bytes = _make_pdf_bytes("Backpropagation computes gradients using the chain rule.")
    client.post(
        "/upload",
        headers={"X-Session-Id": "ask-session"},
        files={"file": ("ml.pdf", pdf_bytes, "application/pdf")},
    )

    mock_return = (
        "Backpropagation computes gradients using the chain rule.",
        [Citation(document="ml.pdf", page=1, snippet="Backpropagation computes gradients")],
        False,
    )
    with patch("app.main.generate_grounded_answer", return_value=mock_return):
        res = client.post(
            "/ask",
            headers={"X-Session-Id": "ask-session"},
            json={"question": "How does backpropagation work?"},
        )

    assert res.status_code == 200
    data = res.json()
    assert data["refused"] is False
    assert len(data["citations"]) == 1
    assert data["citations"][0]["document"] == "ml.pdf"
    assert data["citations"][0]["page"] == 1
    assert data["latency_ms"] >= 0
