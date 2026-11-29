from app.rag.hybrid_search import reciprocal_rank_fusion
from app.rag.context_builder import build_context


def test_rrf_filters_no_cross_class_mixing_at_fusion_layer():
    dense = [{"chunk_id": 1, "class_level": 7, "subject": "mathematics"}]
    keyword = [{"chunk_id": 2, "class_level": 8, "subject": "science"}]
    fused = reciprocal_rank_fusion(dense, keyword)
    assert {item["class_level"] for item in fused} == {7, 8}


def test_context_builder_includes_source_metadata():
    context = build_context(
        {"class_level": 7},
        [{
            "source_path": "data/class_7/mathematics/chapter_01/lesson_01.txt",
            "class_level": 7,
            "subject": "mathematics",
            "chapter_id": "chapter_01",
            "lesson_id": "lesson_01",
            "chunk_text": "A fraction is part of a whole.",
        }],
    )
    assert "chapter_01" in context
    assert "lesson_01" in context
