from pydantic import BaseModel, Field


class EmbedRequest(BaseModel):
    texts: list[str]


class EmbedResponse(BaseModel):
    model: str
    dimensions: int
    embeddings: list[list[float]]
