"""Repositories for student profiles, sessions, messages, and indexed subjects."""
from app.database.connection import get_connection


def get_or_create_student(student_id: str, class_level: int, preferred_language: str, student_name: str | None = None) -> dict:
    with get_connection() as conn:
        row = conn.execute(
            """
            INSERT INTO student_profiles (student_id, student_name, class_level, preferred_language)
            VALUES (%s,%s,%s,%s)
            ON CONFLICT (student_id) DO UPDATE SET
                student_name=COALESCE(EXCLUDED.student_name, student_profiles.student_name),
                class_level=EXCLUDED.class_level,
                preferred_language=EXCLUDED.preferred_language,
                updated_at=NOW()
            RETURNING id, student_id, student_name, class_level, preferred_language
            """,
            (student_id, student_name, class_level, preferred_language),
        ).fetchone()
    return {"id": row[0], "student_id": row[1], "student_name": row[2],
            "class_level": row[3], "preferred_language": row[4]}


def get_student(student_id: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, student_id, student_name, class_level, preferred_language FROM student_profiles WHERE student_id=%s",
            (student_id,),
        ).fetchone()
    if not row:
        return None
    return {"id": row[0], "student_id": row[1], "student_name": row[2],
            "class_level": row[3], "preferred_language": row[4]}


def get_subjects(class_level: int) -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT subject FROM ai_documents WHERE class_level=%s ORDER BY subject",
            (class_level,),
        ).fetchall()
    return [row[0] for row in rows]


def get_indexed_classes() -> list[int]:
    with get_connection() as conn:
        rows = conn.execute("SELECT DISTINCT class_level FROM ai_documents ORDER BY class_level").fetchall()
    return [row[0] for row in rows]


def get_profile_session(session_id: int, student_profile_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, session_title FROM chat_sessions WHERE id=%s AND student_id=%s",
            (session_id, student_profile_id),
        ).fetchone()
    return {"id": row[0], "session_title": row[1]} if row else None


def create_session(student_profile_id: int, title: str | None = None) -> int:
    with get_connection() as conn:
        row = conn.execute(
            "INSERT INTO chat_sessions (student_id, session_title) VALUES (%s,%s) RETURNING id",
            (student_profile_id, title),
        ).fetchone()
    return row[0]


def append_message(session_id: int, role: str, message: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO chat_messages (session_id, role, message) VALUES (%s,%s,%s)",
            (session_id, role, message),
        )


def get_history(session_id: int, student_profile_id: int, max_turns: int) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT m.role, m.message
            FROM chat_messages m
            JOIN chat_sessions s ON s.id=m.session_id
            WHERE m.session_id=%s AND s.student_id=%s
            ORDER BY m.created_at DESC, m.id DESC
            LIMIT %s
            """,
            (session_id, student_profile_id, max_turns * 2),
        ).fetchall()
    ordered = list(reversed(rows))
    return [{"role": row[0], "content": row[1]} for row in ordered]


def list_sessions(student_id: str) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT s.id, s.session_title, s.created_at, s.updated_at
            FROM chat_sessions s JOIN student_profiles p ON p.id=s.student_id
            WHERE p.student_id=%s ORDER BY s.updated_at DESC
            """,
            (student_id,),
        ).fetchall()
    return [{"session_id": row[0], "session_title": row[1],
             "created_at": row[2].isoformat(), "updated_at": row[3].isoformat()} for row in rows]


def get_session_history(session_id: int, student_profile_id: int) -> list[dict]:
    with get_connection() as conn:
        owned = conn.execute(
            "SELECT 1 FROM chat_sessions WHERE id=%s AND student_id=%s",
            (session_id, student_profile_id),
        ).fetchone()
        if not owned:
            return []
        rows = conn.execute(
            "SELECT role, message, created_at FROM chat_messages WHERE session_id=%s ORDER BY created_at, id",
            (session_id,),
        ).fetchall()
    return [{"role": row[0], "message": row[1], "created_at": row[2].isoformat()} for row in rows]


def delete_session(session_id: int, student_profile_id: int) -> bool:
    with get_connection() as conn:
        row = conn.execute(
            "DELETE FROM chat_sessions WHERE id=%s AND student_id=%s RETURNING id",
            (session_id, student_profile_id),
        ).fetchone()
    return row is not None


def list_documents(
    search: str = "",
    class_level: int | None = None,
    subject: str = "",
    limit: int = 25,
    offset: int = 0,
) -> tuple[list[dict], int]:
    filters = []
    values: list[object] = []
    if class_level is not None:
        filters.append("d.class_level = %s")
        values.append(class_level)
    if subject:
        filters.append("d.subject = %s")
        values.append(subject)
    if search:
        filters.append(
            """(
                d.source_path ILIKE %s OR d.subject ILIKE %s OR
                d.chapter_id ILIKE %s OR COALESCE(d.chapter_title, '') ILIKE %s OR
                COALESCE(d.lesson_title, '') ILIKE %s OR
                COALESCE(d.source_text, '') ILIKE %s OR EXISTS (
                    SELECT 1 FROM ai_content_vectors matched
                    WHERE matched.document_id=d.id AND matched.chunk_text ILIKE %s
                )
            )"""
        )
        values.extend([f"%{search}%"] * 7)
    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    with get_connection() as conn:
        total = conn.execute(
            f"SELECT COUNT(*) FROM ai_documents d {where_sql}",
            values,
        ).fetchone()[0]
        rows = conn.execute(
            f"""
            SELECT d.id, d.class_level, d.subject, d.chapter_id, d.lesson_id,
                   d.document_type, d.chapter_title, d.lesson_title, d.source_path,
                   d.content_hash, d.is_edited, d.updated_at,
                   COUNT(v.id) AS chunk_count
            FROM ai_documents d
            LEFT JOIN ai_content_vectors v ON v.document_id=d.id
            {where_sql}
            GROUP BY d.id
            ORDER BY d.class_level, d.subject, d.source_path
            LIMIT %s OFFSET %s
            """,
            [*values, limit, offset],
        ).fetchall()
    documents = [
        {
            "id": row[0],
            "class_level": row[1],
            "subject": row[2],
            "chapter_id": row[3],
            "lesson_id": row[4],
            "document_type": row[5],
            "chapter_title": row[6],
            "lesson_title": row[7],
            "source_path": row[8],
            "content_hash": row[9],
            "is_edited": row[10],
            "updated_at": row[11].isoformat(),
            "chunk_count": row[12],
        }
        for row in rows
    ]
    return documents, total


def get_document_record(document_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, class_level, subject, chapter_id, lesson_id, document_type,
                   book_title, chapter_title, lesson_title, source_path,
                   source_pdf_pages, content_hash, language, source_text, is_edited
            FROM ai_documents WHERE id=%s
            """,
            (document_id,),
        ).fetchone()
        if not row:
            return None
        chunk_count = conn.execute(
            "SELECT COUNT(*) FROM ai_content_vectors WHERE document_id=%s",
            (document_id,),
        ).fetchone()[0]
    return {
        "id": row[0],
        "class_level": row[1],
        "subject": row[2],
        "chapter_id": row[3],
        "lesson_id": row[4],
        "document_type": row[5],
        "book_title": row[6],
        "chapter_title": row[7],
        "lesson_title": row[8],
        "source_path": row[9],
        "source_pdf_pages": row[10],
        "content_hash": row[11],
        "language": row[12],
        "source_text": row[13],
        "is_edited": row[14],
        "chunk_count": chunk_count,
    }


def get_document_chunks(document_id: int) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, chunk_index, chunk_text, token_count, model_name, embedding_dim,
                   embedding
            FROM ai_content_vectors WHERE document_id=%s ORDER BY chunk_index
            """,
            (document_id,),
        ).fetchall()
    return [
        {
            "id": row[0],
            "chunk_index": row[1],
            "chunk_text": row[2],
            "token_count": row[3],
            "model_name": row[4],
            "embedding_dim": row[5],
            "embedding_preview": [float(value) for value in row[6].to_list()[:8]],
        }
        for row in rows
    ]


def get_chunk_embedding(document_id: int, chunk_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT v.id, v.chunk_index, v.model_name, v.embedding_dim, v.embedding
            FROM ai_content_vectors v
            WHERE v.document_id=%s AND v.id=%s
            """,
            (document_id, chunk_id),
        ).fetchone()
    if not row:
        return None
    return {
        "chunk_id": row[0],
        "chunk_index": row[1],
        "model_name": row[2],
        "dimensions": row[3],
        "embedding": [float(value) for value in row[4].to_list()],
    }
