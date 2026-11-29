from app.llm.prompts import SYSTEM_PROMPT
from app.rag.context_builder import build_context
from app.rag import rag_chain


def test_personalized_prompt_contains_profile():
    prompt = SYSTEM_PROMPT.format(
        class_level=7,
        subject="mathematics",
        preferred_language="bangla",
        retrieved_context="context",
        chat_history="No previous conversation.",
        question="ভগ্নাংশ কী?",
    )
    assert "Class 7" in prompt
    assert "mathematics" in prompt
    assert "bangla" in prompt
    assert "Do not add facts from memory" in prompt
    assert "Every factual sentence must be directly supported" in prompt
    assert "one numbered entry per item" in prompt
    assert "include all and only the items stated in the textbook" in prompt
    assert "Do not add a source, reference, or citation footer" in prompt


def test_context_builder_handles_empty_retrieval():
    assert "No relevant" in build_context({"class_level": 7}, [])


def test_context_builder_labels_textbook_passages():
    context = build_context({}, [{
        "source_path": "class_7/agriculture_studies/chapter_02/lesson_02.txt",
        "class_level": 7,
        "subject": "agriculture studies",
        "chapter_id": "chapter_02",
        "lesson_id": "lesson_02",
        "chapter_title": "Agricultural Technology",
        "lesson_title": "Irrigation Methods",
        "chunk_text": "Five methods are described.",
    }])

    assert "Textbook passage 1" in context
    assert "lesson title: Irrigation Methods" in context
    assert "--- BEGIN TEXTBOOK EXCERPT ---" in context
    assert "Five methods are described." in context


def test_answer_question_uses_generation_top_k(monkeypatch):
    observed = {}

    def fake_retrieve(question, class_level, subject, top_k=None):
        observed.update(question=question, class_level=class_level, subject=subject, top_k=top_k)
        return []

    monkeypatch.setattr(rag_chain, "retrieve", fake_retrieve)
    rag_chain.answer_question(
        "List irrigation methods",
        {"class_level": 7, "subject": "agriculture studies", "preferred_language": "bangla"},
    )

    assert observed == {
        "question": "List irrigation methods",
        "class_level": 7,
        "subject": "agriculture studies",
        "top_k": rag_chain.GENERATION_TOP_K,
    }


def test_bangla_question_is_translated_for_retrieval(monkeypatch):
    observed = {}
    chat_calls = []

    def fake_chat(messages):
        chat_calls.append(messages)
        return "irrigation methods five" if len(chat_calls) == 1 else "Answer"

    def fake_retrieve(question, class_level, subject, top_k=None):
        observed["question"] = question
        return []

    monkeypatch.setattr(rag_chain, "chat", fake_chat)
    monkeypatch.setattr(rag_chain, "retrieve", fake_retrieve)
    rag_chain.answer_question(
        "সেচের পাঁচটি পদ্ধতি কী?",
        {"class_level": 7, "subject": "agriculture_studies", "preferred_language": "bangla"},
    )

    assert observed["question"] == "irrigation methods five"
    assert len(chat_calls) == 1
    assert "Convert the student's latest question" in chat_calls[0][0]["content"]


def test_answer_question_limits_source_list_to_two_documents(monkeypatch):
    source_paths = [
        "class_7/science/chapter_12/lesson_05.txt",
        "class_7/science/chapter_12/lesson_01.txt",
        "class_7/science/chapter_11/lesson_04.txt",
    ]
    chunks = [{
        "chunk_id": index,
        "chunk_text": "Textbook excerpt.",
        "class_level": 7,
        "subject": "science",
        "chapter_id": source_path.split("/")[2],
        "lesson_id": source_path.rsplit("/", 1)[-1].removesuffix(".txt"),
        "document_type": "lesson",
        "source_path": source_path,
    } for index, source_path in enumerate(source_paths, start=1)]
    monkeypatch.setattr(rag_chain, "retrieve", lambda *args, **kwargs: chunks)
    monkeypatch.setattr(rag_chain, "chat", lambda messages: "Textbook-grounded answer.")

    result = rag_chain.answer_question(
        "Explain the topic",
        {"class_level": 7, "subject": "science", "preferred_language": "english"},
    )

    assert [source["source_path"] for source in result["sources"]] == [
        source_paths[0],
        source_paths[1],
    ]


def test_generated_source_footer_is_removed():
    answer = "সেচের পাঁচটি পদ্ধতি হলো:\n\n(সকল তথ্য শিক্ষার বইয়ের 2.1 থেকে 2.5 নম্বর চিত্রে উল্লেখিত।)"

    assert rag_chain._strip_generated_source_footer(answer) == "সেচের পাঁচটি পদ্ধতি হলো:"
