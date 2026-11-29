"""REST API for searching, inspecting, and reindexing textbook documents."""
import logging

from flask import Blueprint, jsonify, request

from app.database import repositories
from app.services import document_service

document_bp = Blueprint("documents", __name__, url_prefix="/api/documents")


@document_bp.get("")
def list_documents():
    try:
        page = int(request.args.get("page", "1"))
        page_size = min(int(request.args.get("page_size", "25")), 100)
        class_text = request.args.get("class_level", "").strip()
        class_level = int(class_text) if class_text else None
    except ValueError:
        return jsonify({"error": "page, page_size, and class_level must be integers"}), 400
    if page < 1 or page_size < 1 or (class_level is not None and class_level not in {6, 7, 8}):
        return jsonify({"error": "Invalid pagination or class level"}), 400

    try:
        documents, total = repositories.list_documents(
            search=request.args.get("q", "").strip(),
            class_level=class_level,
            subject=request.args.get("subject", "").strip(),
            limit=page_size,
            offset=(page - 1) * page_size,
        )
    except Exception:
        logging.exception("Could not search indexed documents")
        return jsonify({"error": "Could not retrieve indexed documents"}), 503
    return jsonify({
        "documents": documents,
        "page": page,
        "page_size": page_size,
        "total": total,
        "pages": (total + page_size - 1) // page_size,
    })


@document_bp.get("/<int:document_id>")
def document_detail(document_id: int):
    try:
        return jsonify(document_service.get_document(document_id))
    except document_service.DocumentNotFoundError:
        return jsonify({"error": "Document not found"}), 404
    except document_service.DocumentSourceError as exc:
        return jsonify({"error": str(exc)}), 409
    except Exception:
        logging.exception("Could not retrieve indexed document")
        return jsonify({"error": "Could not retrieve document"}), 503


@document_bp.get("/<int:document_id>/chunks/<int:chunk_id>/embedding")
def chunk_embedding(document_id: int, chunk_id: int):
    try:
        return jsonify(document_service.get_embedding(document_id, chunk_id))
    except document_service.DocumentNotFoundError:
        return jsonify({"error": "Chunk or document not found"}), 404
    except Exception:
        logging.exception("Could not retrieve chunk embedding")
        return jsonify({"error": "Could not retrieve embedding"}), 503


@document_bp.put("/<int:document_id>")
def edit_document(document_id: int):
    payload = request.get_json(silent=True) or {}
    content = payload.get("content")
    expected_hash = payload.get("expected_content_hash")
    if not isinstance(content, str) or not isinstance(expected_hash, str) or not expected_hash:
        return jsonify({"error": "content and expected_content_hash are required"}), 400
    try:
        result = document_service.update_document(document_id, content, expected_hash)
    except document_service.DocumentNotFoundError:
        return jsonify({"error": "Document not found"}), 404
    except document_service.DocumentConflictError as exc:
        return jsonify({"error": str(exc)}), 409
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        logging.exception("Could not save and reindex document")
        return jsonify({"error": "Could not save and reindex document"}), 503
    return jsonify({"success": True, **result})
