from contextlib import nullcontext

from app.factory import create_app
from app.services import document_service


def test_dashboard_and_chat_pages_are_separate():
    client = create_app().test_client()
    assert client.get("/").status_code == 302
    assert client.get("/dashboard").status_code == 200
    assert b"Indexed documents" in client.get("/dashboard").data
    assert client.get("/chat").status_code == 200
    assert b"Conversation history" in client.get("/chat").data


def test_document_search_api_passes_filters(monkeypatch):
    seen = {}

    def fake_list_documents(**kwargs):
        seen.update(kwargs)
        return ([{"id": 4}], 1)

    monkeypatch.setattr("app.routes.document_routes.repositories.list_documents", fake_list_documents)
    response = create_app().test_client().get(
        "/api/documents?q=fractions&class_level=7&subject=mathematics&page=2&page_size=10"
    )
    assert response.status_code == 200
    assert response.json["total"] == 1
    assert seen == {
        "search": "fractions",
        "class_level": 7,
        "subject": "mathematics",
        "limit": 10,
        "offset": 10,
    }


def test_document_edit_replaces_chunks_with_dimensioned_vectors(monkeypatch):
    expected_hash = "current-hash"
    monkeypatch.setattr(
        document_service.repositories,
        "get_document_record",
        lambda document_id: {"id": document_id, "content_hash": expected_hash},
    )
    monkeypatch.setattr(document_service, "split_text", lambda text: [
        {"text": "edited chunk", "token_count": 2}
    ])
    monkeypatch.setattr(document_service, "embed_texts", lambda texts: [[0.25] * 1024])

    class FakeConnection:
        def __init__(self):
            self.statements = []

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def transaction(self):
            return nullcontext()

        def execute(self, query, params=()):
            self.statements.append((query, params))
            if "SELECT content_hash" in query:
                return FakeCursor((expected_hash,))
            return FakeCursor(None)

    class FakeCursor:
        def __init__(self, row):
            self.row = row

        def fetchone(self):
            return self.row

    connection = FakeConnection()
    monkeypatch.setattr(document_service, "get_connection", lambda: connection)

    result = document_service.update_document(3, "Edited source text", expected_hash)

    insert = next((query, params) for query, params in connection.statements if "INSERT INTO ai_content_vectors" in query)
    assert result["chunks_created"] == 1
    assert result["embedding_dimensions"] == 1024
    assert insert[1][6] == 1024
    assert "is_edited=TRUE" in next(query for query, _ in connection.statements if "UPDATE ai_documents" in query)
