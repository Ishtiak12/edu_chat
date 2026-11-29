"""Report the discovered educational dataset without modifying it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.document_loader import discover_classes, discover_subjects, load_documents
from config import DATA_DIR


if __name__ == "__main__":
    documents = list(load_documents(DATA_DIR))
    print({
        "classes": discover_classes(DATA_DIR),
        "subject_counts": {
            str(level): len(discover_subjects(DATA_DIR, level))
            for level in discover_classes(DATA_DIR)
        },
        "documents": len(documents),
        "lessons": sum(doc["document_type"] == "lesson" for doc in documents),
        "chapter_info": sum(doc["document_type"] == "chapter_info" for doc in documents),
    })
