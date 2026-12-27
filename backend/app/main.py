import json
from pathlib import Path
import time
import uuid

from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.generation.gemini_client import generate_grounded_answer
from app.ingestion.chunker import chunk_pages
from app.ingestion.ocr import ocr_image_bytes
from app.ingestion.pdf_extractor import extract_pdf_pages
from app.models import (
    AskRequest,
    AskResponse,
    DeleteResponse,
    DocumentInfo,
    FeedbackRequest,
    FeedbackResponse,
    HealthResponse,
    UploadResponse,
)
from app.retrieval.retriever import retrieve_chunks
from app.session import DocumentRecord, session_store

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}

app = FastAPI(title="AskDocly API", version="0.1.0")

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _require_session(x_session_id: str | None) -> str:
    if not x_session_id or not x_session_id.strip():
        raise HTTPException(status_code=400, detail="X-Session-Id header is required")
    return x_session_id.strip()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    x_session_id: str | None = Header(default=None),
) -> UploadResponse:
    session_id = _require_session(x_session_id)
    filename = file.filename or "untitled"
    ext = Path(filename).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: PDF, PNG, JPG, JPEG.",
        )

    file_bytes = await file.read()
    max_bytes = settings.max_file_size_mb * 1024 * 1024
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(file_bytes) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {settings.max_file_size_mb} MB limit.",
        )

    document_id = f"doc_{uuid.uuid4().hex[:10]}"

    if ext == ".pdf":
        try:
            pages = extract_pdf_pages(file_bytes)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid PDF file: {exc}") from exc
    else:
        ocr_text = ocr_image_bytes(file_bytes)
        pages = [(1, ocr_text)]

    chunks = chunk_pages(
        pages=pages,
        document_name=filename,
        document_id=document_id,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    record = DocumentRecord(
        document_id=document_id,
        filename=filename,
        pages=len(pages),
        chunks=chunks,
    )
    session_store.add_document(session_id, record)

    return UploadResponse(
        document_id=document_id,
        filename=filename,
        pages=len(pages),
        chunks=len(chunks),
    )


@app.get("/documents", response_model=list[DocumentInfo])
def list_documents(
    x_session_id: str | None = Header(default=None),
) -> list[DocumentInfo]:
    session_id = _require_session(x_session_id)
    return session_store.list_documents(session_id)


@app.delete("/documents/{document_id}", response_model=DeleteResponse)
def delete_document(
    document_id: str,
    x_session_id: str | None = Header(default=None),
) -> DeleteResponse:
    session_id = _require_session(x_session_id)
    deleted = session_store.delete_document(session_id, document_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found in this session.")
    return DeleteResponse(deleted=document_id)


@app.post("/ask", response_model=AskResponse)
def ask_question(
    payload: AskRequest,
    x_session_id: str | None = Header(default=None),
) -> AskResponse:
    session_id = _require_session(x_session_id)
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    start = time.perf_counter()
    chunks = session_store.get_chunks(session_id)
    retrieved = retrieve_chunks(
        query=question,
        chunks=chunks,
        mode=settings.retrieval_mode,
        top_k=5,
    )
    top_chunks = [chunk for chunk, _score in retrieved]

    try:
        answer, citations, refused = generate_grounded_answer(question, top_chunks)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    latency_ms = int((time.perf_counter() - start) * 1000)
    return AskResponse(
        answer=answer,
        citations=citations,
        refused=refused,
        retrieval_mode=settings.retrieval_mode,
        latency_ms=latency_ms,
    )


@app.post("/feedback", response_model=FeedbackResponse, status_code=201)
def submit_feedback(
    payload: FeedbackRequest,
    x_session_id: str | None = Header(default=None),
) -> FeedbackResponse:
    session_id = _require_session(x_session_id)
    record = {
        "session_id": session_id,
        "helpful": payload.helpful,
        "comment": payload.comment.strip(),
        "save_qa": payload.save_qa,
    }
    if payload.save_qa:
        record["question"] = payload.question
        record["answer"] = payload.answer

    feedback_dir = Path("feedback_data")
    feedback_dir.mkdir(exist_ok=True)
    with (feedback_dir / "feedback.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    return FeedbackResponse(status="recorded")
