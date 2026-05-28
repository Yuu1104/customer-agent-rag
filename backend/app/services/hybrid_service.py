from __future__ import annotations
 
from app.rag.bm25_retriever import get_bm25_retriever
from app.rag.reranker import get_reranker
from app.schemas.hybrid_schema import BM25Response, HybridResponse, SearchResult
from app.services.rag_service import retrieve_only
 
 
def bm25_retrieve_only(
    query: str,
    product: str | None = None,
    language: str | None = None,
    top_k: int = 5,
) -> BM25Response:
    """只执行 BM25 检索。
 
    对应 /api/bm25_retrieve，用于单独观察关键词检索效果。
    """
 
    retriever = get_bm25_retriever()
 
    raw_results = retriever.search(
        query=query,
        product=product,
        language=language,
        top_k=top_k,
    )
 
    results: list[SearchResult] = []
    for item in raw_results:
        score = item.get("score")
        results.append(
            SearchResult(
                chunk_id=item.get("chunk_id", ""),
                text=item.get("text", ""),
                metadata=item.get("metadata", {}),
                score=score,
                bm25_score=score,
                vector_score=None,
                distance=None,
                rrf_score=None,
                rerank_score=None,
                source="bm25",
            )
        )
 
    return BM25Response(query=query, results=results)
 
 
def _vector_results_to_search_results(vector_response) -> list[SearchResult]:
    """把原来的向量检索结果转成统一 SearchResult。"""
 
    results: list[SearchResult] = []
 
    for item in vector_response.results:
        vector_score = None
        if item.distance is not None:
            # distance 越小越相关；这里临时转成 score，方便统一观察。
            vector_score = 1.0 / (1.0 + float(item.distance))
 
        results.append(
            SearchResult(
                chunk_id=item.chunk_id,
                text=item.text,
                metadata=item.metadata,
                score=vector_score,
                bm25_score=None,
                vector_score=vector_score,
                distance=item.distance,
                rrf_score=None,
                rerank_score=None,
                source="vector",
            )
        )
 
    return results
 
 
def _merge_candidates(
    bm25_results: list[SearchResult],
    vector_results: list[SearchResult],
) -> list[SearchResult]:
    """合并 BM25 和 Vector 候选，并按 chunk_id 去重。
 
    如果同一 chunk 同时被 BM25 和 Vector 召回，则合并它的分数信息，source 标记为 bm25+vector。
    """
 
    merged_map: dict[str, SearchResult] = {}
 
    for item in bm25_results + vector_results:
        if item.chunk_id not in merged_map:
            merged_map[item.chunk_id] = item
            continue
 
        old = merged_map[item.chunk_id]
        data = old.model_dump() if hasattr(old, "model_dump") else old.dict()
 
        # 合并分数：旧结果可能来自 BM25，新结果可能来自 Vector。
        data["bm25_score"] = data.get("bm25_score") or item.bm25_score
        data["vector_score"] = data.get("vector_score") or item.vector_score
        data["distance"] = data.get("distance") if data.get("distance") is not None else item.distance
 
        old_source = data.get("source", "unknown")
        if item.source not in old_source:
            data["source"] = f"{old_source}+{item.source}"
 
        merged_map[item.chunk_id] = SearchResult(**data)
 
    return list(merged_map.values())
 
 
def _rrf_rank(
    bm25_results: list[SearchResult],
    vector_results: list[SearchResult],
    top_k: int = 5,
    k: int = 60,
) -> list[SearchResult]:
    """RRF 融合排序。
 
    RRF 不直接比较 BM25 score 和 Vector distance，而是比较每一路内部排名。
    公式：score += 1 / (k + rank)
    """
 
    candidate_map: dict[str, SearchResult] = {}
    rrf_scores: dict[str, float] = {}
 
    def add_results(results: list[SearchResult]) -> None:
        for rank, item in enumerate(results, start=1):
            if item.chunk_id not in candidate_map:
                candidate_map[item.chunk_id] = item
            else:
                # 如果重复出现，合并分数信息。
                old = candidate_map[item.chunk_id]
                data = old.model_dump() if hasattr(old, "model_dump") else old.dict()
                data["bm25_score"] = data.get("bm25_score") or item.bm25_score
                data["vector_score"] = data.get("vector_score") or item.vector_score
                data["distance"] = data.get("distance") if data.get("distance") is not None else item.distance
                if item.source not in data.get("source", ""):
                    data["source"] = f"{data.get('source', 'unknown')}+{item.source}"
                candidate_map[item.chunk_id] = SearchResult(**data)
 
            rrf_scores[item.chunk_id] = rrf_scores.get(item.chunk_id, 0.0) + 1.0 / (k + rank)
 
    add_results(bm25_results)
    add_results(vector_results)
 
    ranked: list[SearchResult] = []
    for chunk_id, item in candidate_map.items():
        if hasattr(item, "model_copy"):
            new_item = item.model_copy(update={"rrf_score": rrf_scores.get(chunk_id, 0.0)})
        else:
            data = item.dict()
            data["rrf_score"] = rrf_scores.get(chunk_id, 0.0)
            new_item = SearchResult(**data)
        ranked.append(new_item)
 
    ranked.sort(key=lambda x: x.rrf_score or 0.0, reverse=True)
    return ranked[: top_k]
 
 
def hybrid_retrieve_debug(
    query: str,
    product: str | None = None,
    language: str | None = None,
    top_k: int = 5,
) -> HybridResponse:
    """Hybrid 检索调试版。
 
    Day13-14 后完整流程：
    1. BM25 关键词召回；
    2. Vector 语义召回；
    3. 合并去重形成 hybrid_candidates；
    4. RRF 融合排序得到 ranked_results；
    5. Reranker 精排得到 reranked_results。
    """
 
    # Keep a wider candidate pool before RRF/rerank so evaluation misses are less
    # likely to come from overly aggressive early truncation.
    retrieve_k = max(top_k * 4, 20)
 
    bm25_response = bm25_retrieve_only(
        query=query,
        product=product,
        language=language,
        top_k=retrieve_k,
    )
 
    vector_response = retrieve_only(
        query=query,
        product=product,
        language=language,
        top_k=retrieve_k,
    )
    vector_results = _vector_results_to_search_results(vector_response)
 
    hybrid_candidates = _merge_candidates(
        bm25_results=bm25_response.results,
        vector_results=vector_results,
    )
 
    ranked_results = _rrf_rank(
        bm25_results=bm25_response.results,
        vector_results=vector_results,
        top_k=retrieve_k,
    )
 
    reranker = get_reranker()
    reranked_results = reranker.rerank(
        query=query,
        candidates=ranked_results,
        top_k=top_k,
    )
 
    return HybridResponse(
        query=query,
        bm25_results=bm25_response.results[:top_k],
        vector_results=vector_results[:top_k],
        hybrid_candidates=hybrid_candidates[:retrieve_k],
        ranked_results=ranked_results[:top_k],
        reranked_results=reranked_results,
    )
