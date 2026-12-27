import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.generation.gemini_client import REFUSAL_TEXT, verify_citations
from app.main import app
from app.models import Chunk

client = TestClient(app)


def test_missing_session_header_returns_400():
    res = client.get("/documents")
    assert res.status_code == 400


def test_empty_file_upload_returns_400():
    res = client.post(
        "/upload",
        headers={"X-Session-Id": "err-session"},
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert res.status_code == 400


def test_oversized_file_upload_returns_413(monkeypatch):
    monkeypatch.setattr("app.main.settings.max_file_size_mb", 0)
    res = client.post(
        "/upload",
        headers={"X-Session-Id": "err-session"},
        files={"file": ("big.pdf", b"12345", "application/pdf")},
    )
    assert res.status_code == 413


def test_empty_question_returns_400():
    res = client.post(
        "/ask",
        headers={"X-Session-Id": "err-session"},
        json={"question": "   "},
    )
    assert res.status_code == 400


def test_delete_missing_document_returns_404():
    res = client.delete(
        "/documents/nonexistent",
        headers={"X-Session-Id": "err-session"},
    )
    assert res.status_code == 404


def test_verify_citations_filters_hallucinated_pages():
    retrieved = [
        Chunk(
            chunk_id="c1",
            document_id="d1",
            document_name="notes.pdf",
            page=2,
            text="Some text",
        )
    ]
    raw = [
        {"document": "notes.pdf", "page": 99, "snippet": "Hallucinated page"},
        {"document": "notes.pdf", "page": 2, "snippet": "Some text"},
    ]
    verified = verify_citations(raw, retrieved)
    assert len(verified) == 1
    assert verified[0].page == 2


def test_feedback_respects_save_qa_consent(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    res1 = client.post(
        "/feedback",
        headers={"X-Session-Id": "fb-session"},
        json={
            "helpful": True,
            "comment": "Good",
            "save_qa": False,
            "question": "Secret Q",
            "answer": "Secret A",
        },
    )
    assert res1.status_code == 201

    res2 = client.post(
        "/feedback",
        headers={"X-Session-Id": "fb-session"},
        json={
            "helpful": False,
            "comment": "Missed table",
            "save_qa": True,
            "question": "Saved Q",
            "answer": "Saved A",
        },
    )
    assert res2.status_code == 201

    lines = (Path("feedback_data") / "feedback.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2

    first = json.loads(lines[0])
    assert "question" not in first
    assert "answer" not in first

    second = json.loads(lines[1])
    assert second["question"] == "Saved Q"
    assert second["answer"] == "Saved A"
    assert REFUSAL_TEXT == "That isn't covered in these notes."
