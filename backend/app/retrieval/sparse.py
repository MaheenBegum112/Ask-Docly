import re

from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models import Chunk


def tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric tokenization for BM25."""
    return re.findall(r"[a-z0-9]+", text.lower())


def tfidf_search(
    query: str, chunks: list[Chunk], top_k: int = 5
) -> list[tuple[Chunk, float]]:
    """Rank chunks by TF-IDF cosine similarity to the query."""
    if not chunks or not query.strip():
        return []

    texts = [c.text for c in chunks]
    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        doc_matrix = vectorizer.fit_transform(texts)
    except ValueError:
        return []

    query_vec = vectorizer.transform([query])
    scores = cosine_similarity(query_vec, doc_matrix).flatten()

    ranked_indices = scores.argsort()[::-1][:top_k]
    return [(chunks[i], float(scores[i])) for i in ranked_indices if scores[i] > 0]


def bm25_search(
    query: str, chunks: list[Chunk], top_k: int = 5
) -> list[tuple[Chunk, float]]:
    """Rank chunks using BM25Okapi."""
    if not chunks or not query.strip():
        return []

    tokenized_docs = [tokenize(c.text) for c in chunks]
    tokenized_query = tokenize(query)
    if not tokenized_query or not any(tokenized_docs):
        return []

    bm25 = BM25Okapi(tokenized_docs)
    scores = bm25.get_scores(tokenized_query)

    ranked_indices = scores.argsort()[::-1][:top_k]
    return [(chunks[i], float(scores[i])) for i in ranked_indices if scores[i] > 0]
