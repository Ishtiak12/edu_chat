from fastapi import FastAPI
from config import EMBEDDING_DIM, EMBEDDING_MODEL, MODEL_NAME_TAG
from embedding_service.model import get_model
from embedding_service.schemas import EmbedRequest, EmbedResponse

app = FastAPI(title="BGE-M3 Embedding Service")


@app.get("/health")
def health():
    return {"status": "ok", "model": EMBEDDING_MODEL, "dimensions": EMBEDDING_DIM}


@app.post("/embed", response_model=EmbedResponse)
def embed(payload: EmbedRequest):
    if not payload.texts:
        return EmbedResponse(model=MODEL_NAME_TAG, dimensions=EMBEDDING_DIM, embeddings=[])
    vectors = get_model().encode(payload.texts, normalize_embeddings=True)
    if vectors.ndim != 2 or vectors.shape[1] != EMBEDDING_DIM:
        raise RuntimeError(f"Embedding service returned unexpected shape {vectors.shape}")
    return EmbedResponse(
        model=MODEL_NAME_TAG,
        dimensions=EMBEDDING_DIM,
        embeddings=vectors.tolist(),
    )
