from app.ingestion.chunker import chunk_pages


def test_chunk_pages_preserves_metadata_and_overlap():
    text = "A" * 600
    chunks = chunk_pages(
        pages=[(1, text), (2, "   "), (3, "Short page text.")],
        document_name="notes.pdf",
        document_id="doc_123",
        chunk_size=500,
        chunk_overlap=100,
    )

    assert len(chunks) == 3
    assert chunks[0].chunk_id == "doc_123_p1_c0"
    assert chunks[0].document_name == "notes.pdf"
    assert chunks[0].page == 1
    assert len(chunks[0].text) == 500

    assert chunks[1].chunk_id == "doc_123_p1_c1"
    assert chunks[1].page == 1
    assert len(chunks[1].text) == 200

    assert chunks[2].chunk_id == "doc_123_p3_c0"
    assert chunks[2].page == 3
    assert chunks[2].text == "Short page text."
