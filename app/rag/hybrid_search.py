"""Reciprocal Rank Fusion for dense and keyword search results."""


def reciprocal_rank_fusion(dense_results: list[dict], keyword_results: list[dict], rrf_k: int = 60) -> list[dict]:
    fused: dict[int, dict] = {}
    for rank, result in enumerate(dense_results, start=1):
        entry = fused.setdefault(result["chunk_id"], {**result, "rrf_score": 0.0})
        entry["rrf_score"] += 1.0 / (rrf_k + rank)
    for rank, result in enumerate(keyword_results, start=1):
        entry = fused.setdefault(result["chunk_id"], {**result, "rrf_score": 0.0})
        entry["rrf_score"] += 1.0 / (rrf_k + rank)
    return sorted(fused.values(), key=lambda item: item["rrf_score"], reverse=True)
