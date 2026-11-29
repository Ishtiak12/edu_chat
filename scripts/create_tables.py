"""Create or update the PostgreSQL and pgvector schema."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database.connection import get_connection


SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS ai_documents (
    id BIGSERIAL PRIMARY KEY,
    class_level INTEGER NOT NULL,
    subject VARCHAR(150) NOT NULL,
    chapter_id VARCHAR(100) NOT NULL,
    lesson_id VARCHAR(100),
    document_type VARCHAR(30) NOT NULL,
    book_title TEXT,
    chapter_title TEXT,
    lesson_title TEXT,
    source_path TEXT UNIQUE NOT NULL,
    source_pdf_pages TEXT,
    content_hash VARCHAR(64) NOT NULL,
    language VARCHAR(20),
    source_text TEXT,
    is_edited BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_content_vectors (
    id BIGSERIAL PRIMARY KEY,
    document_id BIGINT NOT NULL REFERENCES ai_documents(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    chunk_text TEXT NOT NULL,
    token_count INTEGER,
    model_name VARCHAR(100) NOT NULL,
    embedding vector(1024) NOT NULL,
    embedding_dim INTEGER NOT NULL DEFAULT 1024,
    search_vector TSVECTOR,
    content_hash VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(document_id, chunk_index)
);

ALTER TABLE ai_documents ADD COLUMN IF NOT EXISTS source_text TEXT;
ALTER TABLE ai_documents ADD COLUMN IF NOT EXISTS is_edited BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE ai_content_vectors ADD COLUMN IF NOT EXISTS embedding_dim INTEGER NOT NULL DEFAULT 1024;

CREATE TABLE IF NOT EXISTS student_profiles (
    id BIGSERIAL PRIMARY KEY,
    student_id VARCHAR(100) UNIQUE NOT NULL,
    student_name VARCHAR(255),
    class_level INTEGER NOT NULL CHECK (class_level IN (6, 7, 8)),
    preferred_language VARCHAR(20) NOT NULL DEFAULT 'bangla',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_sessions (
    id BIGSERIAL PRIMARY KEY,
    student_id BIGINT NOT NULL REFERENCES student_profiles(id) ON DELETE CASCADE,
    session_title TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id BIGINT NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    message TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ai_documents_class_subject_idx
    ON ai_documents(class_level, subject);
CREATE INDEX IF NOT EXISTS ai_content_vectors_document_idx
    ON ai_content_vectors(document_id);
CREATE INDEX IF NOT EXISTS ai_content_vectors_search_idx
    ON ai_content_vectors USING GIN(search_vector);
CREATE INDEX IF NOT EXISTS ai_content_vectors_hnsw_idx
    ON ai_content_vectors USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS chat_messages_session_created_idx
    ON chat_messages(session_id, created_at);
"""


if __name__ == "__main__":
    with get_connection() as conn:
        conn.execute(SCHEMA)
