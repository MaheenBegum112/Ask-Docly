from dataclasses import dataclass, field
from app.models import Chunk, DocumentInfo


@dataclass
class DocumentRecord:
    document_id: str
    filename: str
    pages: int
    chunks: list[Chunk] = field(default_factory=list)

    def to_info(self) -> DocumentInfo:
        return DocumentInfo(
            document_id=self.document_id,
            filename=self.filename,
            pages=self.pages,
            chunks=len(self.chunks),
        )


class SessionStore:
    """In-memory store isolating documents per browser session."""

    def __init__(self) -> None:
        self._sessions: dict[str, dict[str, DocumentRecord]] = {}

    def add_document(self, session_id: str, record: DocumentRecord) -> None:
        if session_id not in self._sessions:
            self._sessions[session_id] = {}
        self._sessions[session_id][record.document_id] = record

    def list_documents(self, session_id: str) -> list[DocumentInfo]:
        docs = self._sessions.get(session_id, {})
        return [doc.to_info() for doc in docs.values()]

    def get_chunks(self, session_id: str) -> list[Chunk]:
        docs = self._sessions.get(session_id, {})
        all_chunks: list[Chunk] = []
        for doc in docs.values():
            all_chunks.extend(doc.chunks)
        return all_chunks

    def delete_document(self, session_id: str, document_id: str) -> bool:
        docs = self._sessions.get(session_id)
        if not docs or document_id not in docs:
            return False
        del docs[document_id]
        return True


session_store = SessionStore()
