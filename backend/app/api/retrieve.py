from fastapi import APIRouter

from app.schemas.retrieve_schema import RetrieveRequest, RetrieveResponse
from app.services.rag_service import retrieve_only


router = APIRouter(prefix="/api", tags=["retrieve"])


@router.post("/retrieve", response_model=RetrieveResponse)
def retrieve(request: RetrieveRequest) -> RetrieveResponse:
    return retrieve_only(
        query=request.query,
        product=request.product,
        language=request.language,
        top_k=request.top_k,
    )