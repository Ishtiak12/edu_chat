"""Hybrid retrieval constrained by class and subject."""
from config import RETRIEVAL_TOP_K, RRF_K
from app.rag.embedding_client import embed_texts
from app.rag.hybrid_search import reciprocal_rank_fusion
from app.rag.vector_store import dense_search, keyword_search


def retrieve(question: str, class_level: int, subject: str, top_k: int | None = None) -> list[dict]:
    top_k = top_k or RETRIEVAL_TOP_K
    embeddings = embed_texts([question])
    if not embeddings:
        return []
    dense = dense_search(embeddings[0], class_level, subject, top_k)
    keyword = keyword_search(question, class_level, subject, top_k)
    return reciprocal_rank_fusion(dense, keyword, RRF_K)[:top_k]
