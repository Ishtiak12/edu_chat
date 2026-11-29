"""Lazy BGE-M3 model loader used by the embedding API."""
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_DEVICE, EMBEDDING_MODEL

_model = None


def get_model():
    global _model
    if _model is None:
        device = None if EMBEDDING_DEVICE == "auto" else EMBEDDING_DEVICE
        _model = SentenceTransformer(EMBEDDING_MODEL, device=device)
    return _model
