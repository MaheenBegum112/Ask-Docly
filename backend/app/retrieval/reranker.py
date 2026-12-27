from sentence_transformers import CrossEncoder

from app.models import Chunk

_RERANKER: CrossEncoder | None = None


def get_reranker() -> CrossEncoder:
    global _RERANKER
    if _RERANKER is None:
        _RERANKER = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return _RERANKER


def rerank_chunks(
    query: str,
    candidates: list[tuple[Chunk, float]],
    top_k: int = 5,
) -> list[tuple[Chunk, float]]:
    """Rerank candidate chunks using a cross-encoder."""
    if not candidates or not query.strip():
        return []

    reranker = get_reranker()
    pairs = [(query, chunk.text) for chunk, _score in candidates]
    scores = reranker.predict(pairs)

    rescored = [
        (chunk, float(score)) for (chunk, _), score in zip(candidates, scores)
    ]
    rescored.sort(key=lambda item: item[1], reverse=True)
    return rescored[:top_k]
