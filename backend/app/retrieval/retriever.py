from app.models import Chunk
from app.retrieval.sparse import bm25_search, tfidf_search


def retrieve_chunks(
    query: str,
    chunks: list[Chunk],
    mode: str = "hybrid_rerank",
    top_k: int = 5,
) -> list[tuple[Chunk, float]]:
    """Dispatch retrieval according to configured mode."""
    normalized = mode.strip().lower()
    if normalized == "tfidf":
        return tfidf_search(query, chunks, top_k=top_k)
    # Dense, hybrid, and rerank will be wired in Phase 5; use BM25 meanwhile.
    return bm25_search(query, chunks, top_k=top_k)
