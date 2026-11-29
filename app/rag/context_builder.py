"""Build student-aware, grounded textbook context."""


def build_context(student_profile: dict, retrieved_chunks: list[dict]) -> str:
    if not retrieved_chunks:
        return "No relevant textbook content was retrieved."
    sections = []
    for index, chunk in enumerate(retrieved_chunks, start=1):
        source = (
            f"[Textbook passage {index} | {chunk['source_path']} | class {chunk['class_level']} | "
            f"{chunk['subject']} | {chunk['chapter_id']}"
        )
        if chunk.get("lesson_id"):
            source += f" | {chunk['lesson_id']}"
        if chunk.get("chapter_title"):
            source += f" | chapter title: {chunk['chapter_title']}"
        if chunk.get("lesson_title"):
            source += f" | lesson title: {chunk['lesson_title']}"
        source += "]"
        sections.append(f"{source}\n--- BEGIN TEXTBOOK EXCERPT ---\n{chunk['chunk_text']}\n--- END TEXTBOOK EXCERPT ---")
    return "\n\n".join(sections)
