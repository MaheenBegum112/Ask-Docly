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
