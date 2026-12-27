from app.models import Chunk
from app.retrieval.dense import dense_search
from app.retrieval.hybrid import reciprocal_rank_fusion
from app.retrieval.reranker import rerank_chunks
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
    if normalized == "bm25":
        return bm25_search(query, chunks, top_k=top_k)
    if normalized == "dense":
        return dense_search(query, chunks, top_k=top_k)

    # hybrid or hybrid_rerank
    bm25_res = bm25_search(query, chunks, top_k=max(top_k * 2, 10))
    dense_res = dense_search(query, chunks, top_k=max(top_k * 2, 10))
    fused = reciprocal_rank_fusion([bm25_res, dense_res], top_k=max(top_k * 2, 10))

    if normalized == "hybrid":
        return fused[:top_k]

    # Default: hybrid_rerank
    return rerank_chunks(query, fused, top_k=top_k)
