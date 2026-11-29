import logging
from flask import Blueprint, jsonify, request

from app.database import repositories
from app.services.chat_service import process_chat
from config import MAX_HISTORY_TURNS

chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")


@chat_bp.post("")
def chat():
    payload = request.get_json(silent=True) or {}
    required = ("student_id", "class_level", "subject", "preferred_language", "question")
    missing = [name for name in required if payload.get(name) in (None, "")]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    question = str(payload["question"]).strip()
    if not question:
        return jsonify({"error": "question is required"}), 400
    try:
        class_level = int(payload["class_level"])
    except (TypeError, ValueError):
        return jsonify({"error": "class_level must be 6, 7, or 8"}), 400
    if class_level not in supported:
        return jsonify({"error": "class_level must be 6, 7, or 8"}), 400
    language = str(payload["preferred_language"]).strip().lower()
    if language not in {"bangla", "english"}:
        return jsonify({"error": "preferred_language must be bangla or english"}), 400

    payload["question"] = question
    try:
        result, error = process_chat(payload)
    except Exception as exc:
        logging.exception("Chat processing failed")
        return jsonify({"error": "Chat service is temporarily unavailable"}), 503
    if error:
        return jsonify({"error": error}), 400
    return jsonify({"success": True, "question": question, **result})


supported = {6, 7, 8}


@chat_bp.get("/sessions/<student_id>")
def sessions(student_id):
    try:
        return jsonify({"sessions": repositories.list_sessions(student_id)})
    except Exception:
        logging.exception("Could not list sessions")
        return jsonify({"error": "Could not retrieve sessions"}), 503


@chat_bp.get("/history/<int:session_id>")
def history(session_id):
    student_id = request.args.get("student_id", "").strip()
    if not student_id:
        return jsonify({"error": "student_id query parameter is required"}), 400
    try:
        profile = repositories.get_student(student_id)
        if not profile:
            return jsonify({"error": "Student not found"}), 404
        history_rows = repositories.get_session_history(session_id, profile["id"])
        if not history_rows:
            session = repositories.get_profile_session(session_id, profile["id"])
            if not session:
                return jsonify({"error": "Session not found or not owned by this student"}), 404
        return jsonify({"session_id": session_id, "history": history_rows})
    except Exception:
        logging.exception("Could not retrieve chat history")
        return jsonify({"error": "Could not retrieve history"}), 503


@chat_bp.delete("/sessions/<int:session_id>")
def delete_session(session_id):
    student_id = request.args.get("student_id", "").strip()
    if not student_id:
        return jsonify({"error": "student_id query parameter is required"}), 400
    profile = repositories.get_student(student_id)
    if not profile:
        return jsonify({"error": "Student not found"}), 404
    try:
        deleted = repositories.delete_session(session_id, profile["id"])
    except Exception:
        logging.exception("Could not delete chat session")
        return jsonify({"error": "Could not delete session"}), 503
    if not deleted:
        return jsonify({"error": "Session not found or not owned by this student"}), 404
    return jsonify({"success": True, "session_id": session_id})
