"""PostgreSQL pgvector and full-text search operations."""
from app.database.connection import get_connection


def dense_search(query_embedding: list[float], class_level: int, subject: str, top_k: int) -> list[dict]:
    sql = """
        SELECT v.id, v.chunk_text, d.class_level, d.subject, d.chapter_id,
               d.lesson_id, d.document_type, d.source_path,
               1 - (v.embedding <=> %s::vector) AS score
        FROM ai_content_vectors v
        JOIN ai_documents d ON d.id = v.document_id
        WHERE d.class_level=%s AND d.subject=%s
        ORDER BY v.embedding <=> %s::vector
        LIMIT %s
    """
    with get_connection() as conn:
        rows = conn.execute(sql, (query_embedding, class_level, subject, query_embedding, top_k)).fetchall()
    return [_row_to_result(row) for row in rows]


def keyword_search(question: str, class_level: int, subject: str, top_k: int) -> list[dict]:
    sql = """
        SELECT v.id, v.chunk_text, d.class_level, d.subject, d.chapter_id,
               d.lesson_id, d.document_type, d.source_path,
               ts_rank_cd(v.search_vector, plainto_tsquery('simple', %s)) AS score
        FROM ai_content_vectors v
        JOIN ai_documents d ON d.id = v.document_id
        WHERE d.class_level=%s AND d.subject=%s
          AND v.search_vector @@ plainto_tsquery('simple', %s)
        ORDER BY score DESC
        LIMIT %s
    """
    with get_connection() as conn:
        rows = conn.execute(sql, (question, class_level, subject, question, top_k)).fetchall()
    return [_row_to_result(row) for row in rows]


def _row_to_result(row) -> dict:
    return {
        "chunk_id": row[0],
        "chunk_text": row[1],
        "class_level": row[2],
        "subject": row[3],
        "chapter_id": row[4],
        "lesson_id": row[5],
        "document_type": row[6],
        "source_path": row[7],
        "score": float(row[8]),
    }


def insert_chunks(*args, **kwargs):
    raise NotImplementedError("Use scripts/ingest_documents.py for transactional chunk insertion.")
