"""Student profile lookup service."""
from app.database.repositories import get_student


def find_student(student_id: str) -> dict | None:
    return get_student(student_id)
