from pathlib import Path
import re

from app.utils.language_detector import detect_language


def _extract_value(text: str, pattern: str) -> str | None:
    match = re.search(pattern, text, re.MULTILINE)
    return match.group(1).strip() if match else None


def extract_metadata(path: Path, text: str, class_level: int, subject: str) -> dict:
    chapter_dir = path.parent.name
    is_chapter_info = path.name == "chapter_info.txt"
    lesson_id = None if is_chapter_info else path.stem
    document_type = "chapter_info" if is_chapter_info else "lesson"

    book_title = _extract_value(text, r"^Book:\s*(.+)$")
    chapter_title = (
        _extract_value(text, r"^Chapter\s+\d+\s*:\s*(.+)$")
        or _extract_value(text, r"^Chapter\s+\d+[^:]*:\s*(.+)$")
    )
    lesson_title = _extract_value(text, r"^Lesson\s+\d+\s*:\s*(.+)$")
    source_pages = _extract_value(text, r"^Source PDF pages:\s*(.+)$")

    return {
        "chapter_id": chapter_dir,
        "lesson_id": lesson_id,
        "document_type": document_type,
        "book_title": book_title,
        "chapter_title": chapter_title,
        "lesson_title": lesson_title,
        "source_pdf_pages": source_pages,
        "language": detect_language(text),
    }
