"""Dataset discovery and UTF-8 document loading."""
from pathlib import Path
from typing import Iterator

from app.rag.metadata_extractor import extract_metadata


def discover_classes(data_dir: str = "data") -> list[int]:
    root = Path(data_dir)
    if not root.exists():
        return []
    return sorted(
        int(p.name.split("_", 1)[1])
        for p in root.iterdir()
        if p.is_dir() and p.name.startswith("class_") and p.name.split("_", 1)[1].isdigit()
    )


def discover_subjects(data_dir: str = "data", class_level: int | None = None) -> list[str]:
    root = Path(data_dir)
    roots = [root / f"class_{class_level}"] if class_level is not None else [
        root / f"class_{level}" for level in discover_classes(data_dir)
    ]
    subjects = set()
    for class_root in roots:
        if class_root.is_dir():
            subjects.update(p.name for p in class_root.iterdir() if p.is_dir())
    return sorted(subjects)


def load_documents(data_dir: str = "data") -> Iterator[dict]:
    root = Path(data_dir)
    for class_dir in sorted(root.glob("class_*")):
        if not class_dir.is_dir():
            continue
        class_level_text = class_dir.name.removeprefix("class_")
        if not class_level_text.isdigit():
            continue
        class_level = int(class_level_text)
        for subject_dir in sorted(p for p in class_dir.iterdir() if p.is_dir()):
            for chapter_dir in sorted(p for p in subject_dir.iterdir() if p.is_dir()):
                if not chapter_dir.name.startswith("chapter_"):
                    continue
                for path in sorted(chapter_dir.glob("*.txt")):
                    if path.name == "chapter_info.txt" or path.name.startswith("lesson_"):
                        try:
                            text = path.read_text(encoding="utf-8")
                        except (OSError, UnicodeDecodeError):
                            continue
                        if not text.strip():
                            continue
                        relative = path.relative_to(root).as_posix()
                        yield {
                            "class_level": class_level,
                            "subject": subject_dir.name,
                            "source_path": relative,
                            "text": text,
                            **extract_metadata(path, text, class_level, subject_dir.name),
                        }


def load_lessons(data_dir: str = "data") -> Iterator[dict]:
    """Backward-compatible lesson iterator."""
    for document in load_documents(data_dir):
        yield document
