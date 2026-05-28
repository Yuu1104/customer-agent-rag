from typing import Any
 
from pydantic import BaseModel, Field
 
 
class HybridRequest(BaseModel):
    """BM25 / Hybrid / Rerank 调试接口请求体。"""
 
    query: str = Field(..., description="用户查询")
    product: str | None = Field(default=None, description="产品过滤条件")
    language: str | None = Field(default=None, description="语言过滤条件")
    top_k: int = Field(default=5, ge=1, le=20, description="最终返回结果数量")
 
 
class SearchResult(BaseModel):
    """统一检索结果结构。
 
    BM25、Vector、RRF、Reranker 都使用这一套结构，避免每一层格式不一致。
    """
 
    chunk_id: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)
 
    # 通用调试分数：BM25 结果中通常等于 bm25_score；Vector 结果中可由 distance 临时换算。
    score: float | None = None
 
    # BM25 原始分数，越大越相关。
    bm25_score: float | None = None
 
    # 向量检索分数，通常由 distance 临时换算，越大越相关。
    vector_score: float | None = None
 
    # 向量距离，通常越小越相关。
    distance: float | None = None
 
    # RRF 融合排序分数，越大越靠前。
    rrf_score: float | None = None
 
    # Reranker 精排分数，越大越靠前。
    rerank_score: float | None = None
 
    # 结果来源：bm25 / vector / bm25+vector / rrf / rerank
    source: str = Field(default="unknown", description="结果来源")
 
 
class BM25Response(BaseModel):
    """BM25 检索响应体。"""
 
    query: str
    results: list[SearchResult] = Field(default_factory=list)
 
 
class HybridResponse(BaseModel):
    """Hybrid 检索调试响应体。
 
    Day13-14 之后，该接口同时展示：
    - BM25 原始召回结果；
    - Vector 原始召回结果；
    - 合并去重候选；
    - RRF 融合排序结果；
    - Reranker 精排结果。
    """
 
    query: str
    bm25_results: list[SearchResult] = Field(default_factory=list)
    vector_results: list[SearchResult] = Field(default_factory=list)
    hybrid_candidates: list[SearchResult] = Field(default_factory=list)
    ranked_results: list[SearchResult] = Field(default_factory=list)
    reranked_results: list[SearchResult] = Field(default_factory=list)
