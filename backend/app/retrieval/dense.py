import uuid
import chromadb
from sentence_transformers import SentenceTransformer

from app.models import Chunk

_EMBEDDING_MODEL: SentenceTransformer | None = None
_CHROMA_CLIENT = chromadb.Client()


def get_embedding_model() -> SentenceTransformer:
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is None:
        _EMBEDDING_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
    return _EMBEDDING_MODEL


def dense_search(
    query: str, chunks: list[Chunk], top_k: int = 5
) -> list[tuple[Chunk, float]]:
    """Embed chunks and query with sentence-transformers, search via ChromaDB."""
    if not chunks or not query.strip():
        return []

    model = get_embedding_model()
    texts = [c.text for c in chunks]
    doc_embeddings = model.encode(texts, normalize_embeddings=True).tolist()
    query_embedding = model.encode([query], normalize_embeddings=True).tolist()

    col_name = f"col_{uuid.uuid4().hex[:12]}"
    collection = _CHROMA_CLIENT.create_collection(name=col_name)
    try:
        collection.add(
            ids=[c.chunk_id for c in chunks],
            embeddings=doc_embeddings,
            documents=texts,
        )
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, len(chunks)),
        )
    finally:
        _CHROMA_CLIENT.delete_collection(name=col_name)

    chunk_map = {c.chunk_id: c for c in chunks}
    ids = results.get("ids", [[]])[0]
    distances = results.get("distances", [[]])[0]

    ranked: list[tuple[Chunk, float]] = []
    for cid, dist in zip(ids, distances):
        if cid in chunk_map:
            # Convert L2 distance to a similarity-like score
            score = 1.0 / (1.0 + float(dist))
            ranked.append((chunk_map[cid], score))
    return ranked
