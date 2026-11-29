# Personalized Learning Chatbot (RAG Q&A)

Starter project scaffold for a school question-answering chatbot using:
- Qwen3 through Ollama for answer generation
- BAAI/bge-m3 (1024 dimensions) through a FastAPI embedding service
- PostgreSQL + pgvector for semantic retrieval
- Flask for the application API

The supplied `data/` directory is included from the uploaded `data.zip` without changing its contents.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and configure PostgreSQL credentials.
4. Ensure PostgreSQL has the pgvector extension installed and create the configured database.
5. Start Ollama and pull the configured model:
   `ollama pull qwen3:30b-a3b-instruct-2507-q4_K_M`
6. Start the embedding API:
   `uvicorn embedding_service.main:app --host 127.0.0.1 --port 8001`
7. Start Flask:
   `python app.py`

## Important

The implementation includes dynamic dataset discovery, tokenizer chunking, pgvector storage,
hybrid dense/full-text retrieval, Qwen/Ollama generation, conversation history, and Flask APIs.

The chatbot scope is question answering only. It does not include quizzes, assessments, mastery tracking, or recommendations.

## Database setup

1. Start PostgreSQL and create `personalized_learning`.
2. Run `python scripts/create_tables.py`.
3. Start the embedding service: `uvicorn embedding_service.main:app --host 127.0.0.1 --port 8001`
4. Run `python scripts/ingest_documents.py`.
5. Start Ollama and pull the configured model.
6. Run `python app.py`.

## API

- `GET /dashboard` — dataset and index dashboard with search, chunk/embedding inspection, and edit/re-ingest.
- `GET /chat` — personalized chat and saved conversation history.
- `GET /api/documents?q=<text>&class_level=7&subject=mathematics` — search indexed documents.
- `GET /api/documents/<document_id>` — document content and indexed chunks.
- `GET /api/documents/<document_id>/chunks/<chunk_id>/embedding` — full stored vector.
- `PUT /api/documents/<document_id>` — save edited content and re-create its chunks and embeddings.
- `POST /api/chat`
- `GET /api/students/<student_id>`
- `GET /api/students/classes`
- `GET /api/students/subjects/<class_level>`
- `GET /api/chat/sessions/<student_id>`
- `GET /api/chat/history/<session_id>?student_id=STU001`
- `DELETE /api/chat/sessions/<session_id>?student_id=STU001`

Edits made in the dashboard are stored as indexed database content and do not modify
the original educational files. Apply `migrations/002_editable_documents.sql` to an
existing database before using document editing; fresh databases can use
`python scripts/create_tables.py`.
