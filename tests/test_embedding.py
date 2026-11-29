from app.rag.embedding_client import embed_texts


def test_embedding_client_validates_dimension(monkeypatch):
    monkeypatch.setattr(
        "app.rag.embedding_client.requests.post",
        lambda *args, **kwargs: _Response(
            {"model": "bge-m3@1024", "dimensions": 1024, "embeddings": [[0.0] * 1024]}
        ),
    )
    vectors = embed_texts(["test"])
    assert len(vectors[0]) == 1024


class _Response:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload
