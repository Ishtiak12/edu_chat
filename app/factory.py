"""Flask application factory and page/status routes."""
from functools import lru_cache
import logging

from flask import Flask, jsonify, redirect, render_template, url_for
import requests

from app.database.connection import get_connection
from app.rag.document_loader import discover_classes, discover_subjects, load_documents
from app.routes.chat_routes import chat_bp
from app.routes.document_routes import document_bp
from app.routes.student_routes import student_bp
from config import EMBEDDING_MODEL, EMBEDDING_DIM


def create_app() -> Flask:
    app = Flask(__name__, template_folder="../templates")
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
    app.register_blueprint(chat_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(document_bp)

    @app.get("/")
    def index():
        return redirect(url_for("dashboard"))

    @app.get("/dashboard")
    def dashboard():
        return render_template("dashboard.html")

    @app.get("/chat")
    def chat_page():
        return render_template("chat.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "personalized-learning-chatbot"})

    @app.get("/api/status")
    def status():
        embedding_status = {"status": "offline", "model": EMBEDDING_MODEL, "dimensions": EMBEDDING_DIM}
        try:
            response = requests.get("http://127.0.0.1:8001/health", timeout=3)
            response.raise_for_status()
            embedding_status = {**response.json(), "status": "online"}
        except requests.RequestException as exc:
            logging.warning("Embedding service status unavailable: %s", exc)

        counts = {"status": "online", "documents": 0, "chunks": 0, "subjects": 0, "classes": 0}
        try:
            with get_connection() as conn:
                counts["documents"] = conn.execute("SELECT COUNT(*) FROM ai_documents").fetchone()[0]
                counts["chunks"] = conn.execute("SELECT COUNT(*) FROM ai_content_vectors").fetchone()[0]
                counts["subjects"] = conn.execute("SELECT COUNT(DISTINCT subject) FROM ai_documents").fetchone()[0]
                counts["classes"] = conn.execute("SELECT COUNT(DISTINCT class_level) FROM ai_documents").fetchone()[0]
        except Exception as exc:
            logging.exception("Database status unavailable: %s", exc)
            counts["status"] = "offline"

        return jsonify({
            "embedding": embedding_status,
            "indexed": counts,
            "dataset": _dataset_summary(),
        })

    return app


@lru_cache(maxsize=2)
def _dataset_summary() -> dict:
    classes = discover_classes()
    return {
        "documents": sum(1 for _ in load_documents()),
        "classes": classes,
        "subjects": {
            str(level): discover_subjects(class_level=level)
            for level in classes
        },
    }
