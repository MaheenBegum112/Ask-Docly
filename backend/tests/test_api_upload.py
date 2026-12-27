import fitz
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _make_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_upload_list_delete_session_isolation():
    pdf_bytes = _make_pdf_bytes("Gradient descent minimizes the loss function.")

    upload_res = client.post(
        "/upload",
        headers={"X-Session-Id": "session-a"},
        files={"file": ("ml_notes.pdf", pdf_bytes, "application/pdf")},
    )
    assert upload_res.status_code == 201
    data = upload_res.json()
    assert data["filename"] == "ml_notes.pdf"
    assert data["pages"] == 1
    assert data["chunks"] >= 1
    doc_id = data["document_id"]

    # Session A sees the document
    list_a = client.get("/documents", headers={"X-Session-Id": "session-a"})
    assert list_a.status_code == 200
    assert len(list_a.json()) == 1

    # Session B does not see Session A's document
    list_b = client.get("/documents", headers={"X-Session-Id": "session-b"})
    assert list_b.status_code == 200
    assert list_b.json() == []

    # Delete from Session A
    del_res = client.delete(
        f"/documents/{doc_id}", headers={"X-Session-Id": "session-a"}
    )
    assert del_res.status_code == 200
    assert del_res.json() == {"deleted": doc_id}


def test_upload_rejects_unsupported_type():
    res = client.post(
        "/upload",
        headers={"X-Session-Id": "session-a"},
        files={"file": ("malware.exe", b"hello", "application/octet-stream")},
    )
    assert res.status_code == 400
