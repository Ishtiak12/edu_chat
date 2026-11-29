from app.rag.hybrid_search import reciprocal_rank_fusion


def test_rrf_deduplicates_chunks():
    dense = [{"chunk_id": 1, "chunk_text": "one", "score": 0.9}]
    keyword = [{"chunk_id": 1, "chunk_text": "one", "score": 0.8},
               {"chunk_id": 2, "chunk_text": "two", "score": 0.7}]
    fused = reciprocal_rank_fusion(dense, keyword, rrf_k=60)
    assert [item["chunk_id"] for item in fused] == [1, 2]
    assert len(fused) == 2


def test_rrf_sort_is_descending():
    dense = [{"chunk_id": 2, "score": 0.8}, {"chunk_id": 1, "score": 0.7}]
    keyword = [{"chunk_id": 1, "score": 0.9}]
    fused = reciprocal_rank_fusion(dense, keyword)
    assert fused[0]["rrf_score"] >= fused[1]["rrf_score"]
