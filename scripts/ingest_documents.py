"""Idempotent document ingestion for the PostgreSQL pgvector store."""
import hashlib
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pgvector.psycopg import register_vector

from config import DATA_DIR, MODEL_NAME_TAG
from app.database.connection import get_connection
from app.rag.document_loader import load_documents
from app.rag.embedding_client import embed_texts
from app.rag.text_splitter import split_text

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def ingest(data_dir: str = DATA_DIR) -> dict:
    documents = list(load_documents(data_dir))
    summary = {
        "documents_discovered": len(documents),
        "documents_processed": 0,
        "documents_skipped": 0,
        "chunks_created": 0,
        "chunks_updated": 0,
        "errors": 0,
    }
    known_paths = {doc["source_path"] for doc in documents}

    with get_connection() as conn:
        register_vector(conn)
        for document_number, doc in enumerate(documents, start=1):
            try:
                content_hash = hashlib.sha256(doc["text"].encode("utf-8")).hexdigest()

                with conn.transaction():
                    existing = conn.execute(
                        "SELECT id, content_hash, is_edited FROM ai_documents WHERE source_path = %s",
                        (doc["source_path"],),
                    ).fetchone()
                    if existing and (existing[1] == content_hash or existing[2]):
                        summary["documents_skipped"] += 1
                        continue

                    chunks = split_text(doc["text"])
                    if not chunks:
                        summary["errors"] += 1
                        logger.error("No chunks produced for %s", doc["source_path"])
                        continue

                    embeddings = embed_texts([chunk["text"] for chunk in chunks])
                    if len(embeddings) != len(chunks):
                        raise RuntimeError("Embedding count does not match chunk count")

                    if existing:
                        document_id = existing[0]
                        conn.execute(
                            """
                            UPDATE ai_documents SET class_level=%s, subject=%s, chapter_id=%s,
                            lesson_id=%s, document_type=%s, book_title=%s, chapter_title=%s,
                            lesson_title=%s, source_pdf_pages=%s, content_hash=%s, language=%s,
                            source_text=%s, is_edited=FALSE,
                            updated_at=NOW() WHERE id=%s
                            """,
                            (
                                doc["class_level"], doc["subject"], doc["chapter_id"], doc["lesson_id"],
                                doc["document_type"], doc["book_title"], doc["chapter_title"],
                                doc["lesson_title"], doc["source_pdf_pages"], content_hash,
                                doc["language"], doc["text"], document_id,
                            ),
                        )
                        conn.execute("DELETE FROM ai_content_vectors WHERE document_id=%s", (document_id,))
                        summary["chunks_updated"] += len(chunks)
                    else:
                        document_id = conn.execute(
                            """
                            INSERT INTO ai_documents
                            (class_level, subject, chapter_id, lesson_id, document_type, book_title,
                             chapter_title, lesson_title, source_path, source_pdf_pages, content_hash,
                             language, source_text)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                            RETURNING id
                            """,
                            (
                                doc["class_level"], doc["subject"], doc["chapter_id"], doc["lesson_id"],
                                doc["document_type"], doc["book_title"], doc["chapter_title"],
                                doc["lesson_title"], doc["source_path"], doc["source_pdf_pages"],
                                content_hash, doc["language"], doc["text"],
                            ),
                        ).fetchone()[0]
                        summary["chunks_created"] += len(chunks)

                    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                        conn.execute(
                            """
                            INSERT INTO ai_content_vectors
                            (document_id, chunk_index, chunk_text, token_count, model_name, embedding,
                             embedding_dim, search_vector, content_hash)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,
                                    to_tsvector('simple', %s),%s)
                            """,
                            (
                                document_id, index, chunk["text"], chunk["token_count"],
                                MODEL_NAME_TAG, embedding, len(embedding), chunk["text"], content_hash,
                            ),
                        )
                    summary["documents_processed"] += 1

                if document_number == 1 or document_number % 10 == 0:
                    print(
                        f"Ingesting document {document_number}/{len(documents)}: {doc['source_path']}",
                        flush=True,
                    )
            except Exception as exc:
                summary["errors"] += 1
                logger.exception("Failed to ingest %s: %s", doc["source_path"], exc)
                raise

        with conn.transaction():
            if known_paths:
                conn.execute(
                    "DELETE FROM ai_documents WHERE NOT (source_path = ANY(%s))",
                    (list(known_paths),),
                )

    return summary


if __name__ == "__main__":
    print(ingest())
