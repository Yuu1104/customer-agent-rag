from fastapi import APIRouter

from app.schemas.hybrid_schema import HybridRequest, HybridResponse
from app.services.hybrid_service import hybrid_retrieve_debug


router = APIRouter(prefix="/api", tags=["hybrid"])


@router.post("/hybrid_retrieve", response_model=HybridResponse)
def hybrid_retrieve_api(request: HybridRequest) -> HybridResponse:
    """Hybrid 检索调试接口。

    同时返回：
    - bm25_results
    - vector_results
    - hybrid_candidates

    Day10 只是观察候选结果，不做最终排序融合。
    """

    return hybrid_retrieve_debug(
        query=request.query,
        product=request.product,
        language=request.language,
        top_k=request.top_k,
    )