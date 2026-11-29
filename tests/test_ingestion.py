import tempfile
from pathlib import Path

from app.rag.document_loader import discover_classes, discover_subjects, load_documents


def test_dataset_discovery_includes_all_classes():
    assert discover_classes("data") == [6, 7, 8]


def test_loader_excludes_raw_and_skipped():
    documents = list(load_documents("data"))
    assert documents
    assert all("data/_raw" not in doc["source_path"] for doc in documents)
    assert all("_skipped.txt" not in doc["source_path"] for doc in documents)


def test_loader_extracts_lesson_metadata():
    documents = list(load_documents("data"))
    lesson = next(doc for doc in documents if doc["document_type"] == "lesson")
    assert lesson["class_level"] in {6, 7, 8}
    assert lesson["chapter_id"].startswith("chapter_")
    assert lesson["lesson_id"].startswith("lesson_")


def test_dynamic_subject_discovery():
    subjects = discover_subjects("data", 7)
    assert "mathematics" in subjects
    assert "science" in subjects
