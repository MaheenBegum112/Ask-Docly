from app.models import Chunk


def chunk_pages(
    pages: list[tuple[int, str]],
    document_name: str,
    document_id: str,
    chunk_size: int = 500,
    chunk_overlap: int = 100,
) -> list[Chunk]:
    """Split page texts into overlapping chunks, preserving document name, page, and id."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and < chunk_size")

    chunks: list[Chunk] = []
    step = chunk_size - chunk_overlap

    for page_num, text in pages:
        cleaned = " ".join(text.split())
        if not cleaned:
            continue

        start = 0
        part = 0
        while start < len(cleaned):
            end = start + chunk_size
            piece = cleaned[start:end].strip()
            if piece:
                chunk_id = f"{document_id}_p{page_num}_c{part}"
                chunks.append(
                    Chunk(
                        chunk_id=chunk_id,
                        document_id=document_id,
                        document_name=document_name,
                        page=page_num,
                        text=piece,
                    )
                )
                part += 1
            if end >= len(cleaned):
                break
            start += step

    return chunks
