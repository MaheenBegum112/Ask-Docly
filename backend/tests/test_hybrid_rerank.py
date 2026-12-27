from unittest.mock import patch

from app.models import Chunk
from app.retrieval.hybrid import reciprocal_rank_fusion
from app.retrieval.retriever import retrieve_chunks


def _chunks() -> list[Chunk]:
    return [
        Chunk(
            chunk_id="c1",
            document_id="d1",
            document_name="notes.pdf",
            page=1,
            text="Backpropagation computes gradients using the chain rule.",
        ),
        Chunk(
            chunk_id="c2",
            document_id="d1",
            document_name="notes.pdf",
            page=2,
            text="Gradient descent updates model weights.",
        ),
    ]


def test_reciprocal_rank_fusion_combines_lists():
    chunks = _chunks()
    list1 = [(chunks[0], 0.9), (chunks[1], 0.5)]
    list2 = [(chunks[1], 0.8), (chunks[0], 0.7)]
    fused = reciprocal_rank_fusion([list1, list2], k=60, top_k=2)
    assert len(fused) == 2
    # Both appear at rank 1 and rank 2 across the two lists, so scores are equal
    assert fused[0][1] == fused[1][1]


def test_retrieve_chunks_dispatches_hybrid_rerank():
    chunks = _chunks()
    with (
        patch("app.retrieval.retriever.dense_search", return_value=[(chunks[0], 0.9)]),
        patch(
            "app.retrieval.retriever.rerank_chunks", return_value=[(chunks[0], 5.0)]
        ) as mock_rerank,
    ):
        res = retrieve_chunks("backpropagation", chunks, mode="hybrid_rerank", top_k=2)
    assert len(res) == 1
    assert res[0][0].chunk_id == "c1"
    mock_rerank.assert_called_once()
