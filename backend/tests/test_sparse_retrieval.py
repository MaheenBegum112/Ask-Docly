from app.models import Chunk
from app.retrieval.sparse import bm25_search, tfidf_search


def _sample_chunks() -> list[Chunk]:
    return [
        Chunk(
            chunk_id="doc1_p1_c0",
            document_id="doc1",
            document_name="ml.pdf",
            page=1,
            text="Backpropagation computes gradients using the chain rule.",
        ),
        Chunk(
            chunk_id="doc1_p2_c0",
            document_id="doc1",
            document_name="ml.pdf",
            page=2,
            text="Convolutional neural networks are used for image classification.",
        ),
        Chunk(
            chunk_id="doc1_p3_c0",
            document_id="doc1",
            document_name="ml.pdf",
            page=3,
            text="Stochastic gradient descent updates weights iteratively.",
        ),
    ]


def test_tfidf_search_ranks_relevant_chunk_first():
    chunks = _sample_chunks()
    results = tfidf_search("How does backpropagation compute gradients?", chunks, top_k=2)
    assert len(results) >= 1
    assert results[0][0].chunk_id == "doc1_p1_c0"
    assert results[0][1] > 0


def test_bm25_search_ranks_relevant_chunk_first():
    chunks = _sample_chunks()
    results = bm25_search("image classification neural networks", chunks, top_k=2)
    assert len(results) >= 1
    assert results[0][0].chunk_id == "doc1_p2_c0"
    assert results[0][1] > 0


def test_sparse_search_handles_empty_inputs():
    assert tfidf_search("query", [], top_k=5) == []
    assert bm25_search("query", [], top_k=5) == []
    assert tfidf_search("", _sample_chunks(), top_k=5) == []
    assert bm25_search("", _sample_chunks(), top_k=5) == []
