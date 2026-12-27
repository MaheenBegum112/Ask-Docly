from app.models import Chunk


def reciprocal_rank_fusion(
    ranked_lists: list[list[tuple[Chunk, float]]],
    k: int = 60,
    top_k: int = 10,
) -> list[tuple[Chunk, float]]:
    """Combine multiple ranked lists using Reciprocal Rank Fusion (RRF)."""
    scores: dict[str, float] = {}
    chunk_map: dict[str, Chunk] = {}

    for ranked in ranked_lists:
        for rank, (chunk, _score) in enumerate(ranked, start=1):
            chunk_map[chunk.chunk_id] = chunk
            scores[chunk.chunk_id] = scores.get(chunk.chunk_id, 0.0) + 1.0 / (k + rank)

    sorted_ids = sorted(scores.keys(), key=lambda cid: scores[cid], reverse=True)[:top_k]
    return [(chunk_map[cid], scores[cid]) for cid in sorted_ids]
