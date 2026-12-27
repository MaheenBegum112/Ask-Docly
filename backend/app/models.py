from pydantic import BaseModel


class Chunk(BaseModel):
    chunk_id: str
    document_id: str
    document_name: str
    page: int
    text: str


class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    pages: int
    chunks: int


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    pages: int
    chunks: int


class DeleteResponse(BaseModel):
    deleted: str


class HealthResponse(BaseModel):
    status: str


class AskRequest(BaseModel):
    question: str


class Citation(BaseModel):
    document: str
    page: int
    snippet: str


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    refused: bool
    retrieval_mode: str
    latency_ms: int


class FeedbackRequest(BaseModel):
    helpful: bool
    comment: str = ""
    save_qa: bool = False
    question: str | None = None
    answer: str | None = None


class FeedbackResponse(BaseModel):
    status: str
