"""Chat application orchestration."""
from app.database import repositories
from app.rag.rag_chain import answer_question


def process_chat(payload: dict) -> tuple[dict | None, str | None]:
    student_id = str(payload["student_id"]).strip()
    class_level = int(payload["class_level"])
    subject = str(payload["subject"]).strip()
    preferred_language = str(payload["preferred_language"]).strip().lower()

    profile = repositories.get_or_create_student(student_id, class_level, preferred_language)
    if subject not in repositories.get_subjects(class_level):
        return None, f"Subject '{subject}' is not available for Class {class_level}"

    requested_session = payload.get("session_id")
    if requested_session is not None:
        session = repositories.get_profile_session(int(requested_session), profile["id"])
        if not session:
            return None, "Session not found or not owned by this student"
        session_id = int(requested_session)
    else:
        session_id = repositories.create_session(profile["id"], payload["question"][:100])

    history = repositories.get_history(session_id, profile["id"], 10)
    profile["subject"] = subject
    result = answer_question(payload["question"], profile, history)
    repositories.append_message(session_id, "user", payload["question"])
    repositories.append_message(session_id, "assistant", result["answer"])
    with_text = repositories.get_profile_session(session_id, profile["id"])
    if not with_text:
        return None, "Session was not found"
    return {"session_id": session_id, **result}, None
