from fastapi import APIRouter

from app.schemas.hybrid_schema import BM25Response, HybridRequest
from app.services.hybrid_service import bm25_retrieve_only


router = APIRouter(prefix="/api", tags=["bm25"])


@router.post("/bm25_retrieve", response_model=BM25Response)
def bm25_retrieve_api(request: HybridRequest) -> BM25Response:
    """BM25 检索调试接口。

    只返回 BM25 关键词检索结果。
    不调用 LLM。
    不生成最终回答。
    """

    return bm25_retrieve_only(
        query=request.query,
        product=request.product,
        language=request.language,
        top_k=request.top_k,
    )