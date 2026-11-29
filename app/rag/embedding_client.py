import requests
from config import EMBEDDING_SERVICE_URL, EMBEDDING_DIM


def embed_texts(texts):
    if not texts:
        return []
    response = requests.post(
        f"{EMBEDDING_SERVICE_URL.rstrip('/')}/embed",
        json={"texts": texts},
        timeout=120,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("dimensions") != EMBEDDING_DIM:
        raise ValueError("Embedding dimension does not match configured EMBEDDING_DIM")
    embeddings = payload.get("embeddings")
    if not isinstance(embeddings, list) or len(embeddings) != len(texts):
        raise ValueError("Embedding count does not match input text count")
    if any(not isinstance(vector, list) or len(vector) != EMBEDDING_DIM for vector in embeddings):
        raise ValueError("One or more embeddings do not match configured EMBEDDING_DIM")
    return embeddings
