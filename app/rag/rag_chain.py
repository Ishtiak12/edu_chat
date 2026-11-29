"""Question-answering orchestration."""
import re

from app.llm.prompts import SEARCH_QUERY_PROMPT, SYSTEM_PROMPT
from app.llm.qwen_client import chat
from app.rag.context_builder import build_context
from app.rag.retriever import retrieve
from config import GENERATION_TOP_K

_SOURCE_FOOTER = re.compile(
    r"^\s*(?:>\s*)?(?:✅\s*)?(?:\*{1,2})?(?:sources?|references?|citations?|উৎস)(?:\*{1,2})?\s*:",
    re.IGNORECASE,
)
_SOURCE_SUMMARY_FOOTER = re.compile(
    r"^\s*[\[(]?\s*(?:all|সকল)\s+(?:information|facts|তথ্য)\b.*"
    r"(?:book|chapter|lesson|figure|বই|অধ্যায়|পাঠ|চিত্র).*[)\]]?\s*$",
    re.IGNORECASE,
)


def _retrieval_query(question: str, history: list[dict]) -> str:
    if not re.search(r"[\u0980-\u09FF]", question):
        return question

    previous_questions = [
        turn["content"] for turn in history
        if turn.get("role") == "user" and turn.get("content")
    ][-3:]
    user_content = ""
    if previous_questions:
        user_content = "Earlier student questions:\n" + "\n".join(previous_questions) + "\n\n"
    user_content += f"Latest question:\n{question}"
    search_query = chat([
        {"role": "system", "content": SEARCH_QUERY_PROMPT},
        {"role": "user", "content": user_content},
    ]).strip()
    if not search_query:
        raise ValueError("The search query translation was empty.")
    return search_query


def _strip_generated_source_footer(answer: str) -> str:
    lines = answer.rstrip().splitlines()
    while lines and (
        _SOURCE_FOOTER.match(lines[-1]) or _SOURCE_SUMMARY_FOOTER.match(lines[-1])
    ):
        lines.pop()
    return "\n".join(lines).rstrip()


def answer_question(question: str, student_profile: dict, history: list[dict] | None = None) -> dict:
    history = history or []
    search_query = _retrieval_query(question, history)
    chunks = retrieve(
        search_query,
        student_profile["class_level"],
        student_profile["subject"],
        top_k=GENERATION_TOP_K,
    )
    if not chunks:
        return {
            "answer": (
                "এই প্রশ্নের উত্তর প্রদত্ত পাঠ্যবইয়ের সংরক্ষিত সামগ্রীতে পাওয়া যায়নি।"
                if student_profile["preferred_language"] == "bangla"
                else "This information is not available in the supplied textbook content."
            ),
            "sources": [],
        }

    chat_history = "\n".join(
        f"{turn['role'].capitalize()}: {turn['content']}" for turn in history
    ) or "No previous conversation."
    prompt = SYSTEM_PROMPT.format(
        class_level=student_profile["class_level"],
        subject=student_profile["subject"],
        preferred_language=student_profile["preferred_language"],
        retrieved_context=build_context(student_profile, chunks),
        chat_history=chat_history,
        question=question,
    )
    answer = _strip_generated_source_footer(
        chat([{"role": "system", "content": prompt}, {"role": "user", "content": question}])
    )
    sources = []
    seen = set()
    for chunk in chunks:
        if len(sources) == 2:
            break
        source_key = (chunk["class_level"], chunk["subject"], chunk["chapter_id"],
                      chunk["lesson_id"], chunk["document_type"], chunk["source_path"])
        if source_key not in seen:
            seen.add(source_key)
            sources.append({
                "class_level": chunk["class_level"],
                "subject": chunk["subject"],
                "chapter_id": chunk["chapter_id"],
                "lesson_id": chunk["lesson_id"],
                "document_type": chunk["document_type"],
                "source_path": chunk["source_path"],
            })
    return {"answer": answer, "sources": sources}
