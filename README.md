# AskDocly

AskDocly is a grounded study-notes Q&A web app. Upload PDFs or images, ask questions, and get answers **only** from your uploaded documents with document name and page citations. If the answer is not in your notes, AskDocly replies: `"That isn't covered in these notes."`

## Architecture

- **Frontend:** React (Vite), Tailwind CSS, `react-markdown` (deployed on Vercel)
- **Backend:** Python, FastAPI, Pydantic (deployed on Render)
- **Document Ingestion:** PyMuPDF (`pymupdf`) for page-by-page text & table extraction, `pytesseract` + `Pillow` for OCR on low-text/image pages, and custom overlapping chunker
- **Retrieval:** Configurable via `RETRIEVAL_MODE`: `tfidf`, `bm25`, `dense` (`all-MiniLM-L6-v2` + `ChromaDB`), `hybrid` (Reciprocal Rank Fusion), and `hybrid_rerank` (Cross-Encoder `ms-marco-MiniLM-L-6-v2`)
- **Generation:** Gemini API (`google-genai`) with `<document_data>` prompt-injection isolation and post-generation citation verification

## Local Setup

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy ..\.env.example .env   # Add your GEMINI_API_KEY
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### 2. Frontend
```powershell
cd frontend
npm install
npm run dev
```

### 3. Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

## Design Choices
- **Custom Chunker:** Built without LangChain/LlamaIndex so every chunk explicitly carries `chunk_id`, `document_id`, `document_name`, and `page`.
- **Header-Preserving Tables:** Extracted table rows are formatted as `Header: Value | ...` so rows never lose column context when chunked.
- **Citation Verification:** Every `(document, page)` cited by Gemini is checked against the retrieved chunks; hallucinated citations are stripped and trigger refusal.
- **Session Isolation:** Each browser generates an `X-Session-Id` in `localStorage`, isolating uploaded documents per session without requiring user accounts.

## Limitations & Render Deployment Notes
- **Render Free Tier Memory (512 MB RAM):** Loading PyTorch + `sentence-transformers` + `CrossEncoder` + `ChromaDB` requires ~700 MB–1.2 GB RAM and will exceed Render's 512 MB free tier. Use `RETRIEVAL_MODE=bm25` (or `tfidf`) on Render Free, or upgrade to Render Standard (2 GB RAM) for `hybrid_rerank`.
- **Ephemeral Storage:** Render's free disk resets on restart, so in-memory session documents and `feedback_data/feedback.jsonl` are not persistent across redeploys.
- **OCR:** Live OCR requires the `tesseract` binary installed on the host.
