"""Indexed document inspection and confirmed edit/reindex operations."""
import hashlib
from pathlib import Path

from app.database import repositories
from app.database.connection import get_connection
from app.rag.embedding_client import embed_texts
from app.rag.text_splitter import split_text
from app.utils.language_detector import detect_language
from config import DATA_DIR, EMBEDDING_DIM, MODEL_NAME_TAG


class DocumentNotFoundError(Exception):
    pass


class DocumentConflictError(Exception):
    pass


class DocumentSourceError(Exception):
    pass


def _read_document_content(document: dict) -> str:
    if document["source_text"] is not None:
        return document["source_text"]
    root = Path(DATA_DIR).resolve()
    source_path = (root / document["source_path"]).resolve()
    try:
        source_path.relative_to(root)
    except ValueError as exc:
        raise DocumentSourceError("Document source path is outside the configured dataset") from exc
    try:
        return source_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise DocumentSourceError("Original document content could not be read") from exc


def get_document(document_id: int) -> dict:
    document = repositories.get_document_record(document_id)
    if not document:
        raise DocumentNotFoundError
    document["content"] = _read_document_content(document)
    document["chunks"] = repositories.get_document_chunks(document_id)
    document.pop("source_text")
    return document


def get_embedding(document_id: int, chunk_id: int) -> dict:
    embedding = repositories.get_chunk_embedding(document_id, chunk_id)
    if not embedding:
        raise DocumentNotFoundError
    return embedding


def update_document(document_id: int, content: str, expected_hash: str) -> dict:
    if not content.strip():
        raise ValueError("Document content cannot be empty")
    if len(content) > 1_000_000:
        raise ValueError("Document content cannot exceed 1,000,000 characters")

    document = repositories.get_document_record(document_id)
    if not document:
        raise DocumentNotFoundError
    if document["content_hash"] != expected_hash:
        raise DocumentConflictError("This document changed after it was opened. Reload it before saving.")

    chunks = split_text(content)
    if not chunks:
        raise ValueError("Document content did not produce any chunks")
    vectors = embed_texts([chunk["text"] for chunk in chunks])
    if len(vectors) != len(chunks) or any(len(vector) != EMBEDDING_DIM for vector in vectors):
        raise ValueError("Embedding response did not match the configured vector dimensions")

    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    with get_connection() as conn:
        with conn.transaction():
            current = conn.execute(
                "SELECT content_hash FROM ai_documents WHERE id=%s FOR UPDATE",
                (document_id,),
            ).fetchone()
            if not current:
                raise DocumentNotFoundError
            if current[0] != expected_hash:
                raise DocumentConflictError("This document changed after it was opened. Reload it before saving.")

            conn.execute(
                """
                UPDATE ai_documents
                SET source_text=%s, content_hash=%s, language=%s, is_edited=TRUE, updated_at=NOW()
                WHERE id=%s
                """,
                (content, content_hash, detect_language(content), document_id),
            )
            conn.execute("DELETE FROM ai_content_vectors WHERE document_id=%s", (document_id,))
            for index, (chunk, vector) in enumerate(zip(chunks, vectors)):
                conn.execute(
                    """
                    INSERT INTO ai_content_vectors
                    (document_id, chunk_index, chunk_text, token_count, model_name, embedding,
                     embedding_dim, search_vector, content_hash)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,to_tsvector('simple', %s),%s)
                    """,
                    (
                        document_id,
                        index,
                        chunk["text"],
                        chunk["token_count"],
                        MODEL_NAME_TAG,
                        vector,
                        len(vector),
                        chunk["text"],
                        content_hash,
                    ),
                )
    return {
        "document_id": document_id,
        "content_hash": content_hash,
        "chunks_created": len(chunks),
        "embedding_model": MODEL_NAME_TAG,
        "embedding_dimensions": EMBEDDING_DIM,
        "is_edited": True,
    }
