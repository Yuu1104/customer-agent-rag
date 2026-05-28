from fastapi import APIRouter

from app.agents.decomposer_agent import decompose_question
from app.schemas.decompose_schema import DecomposeRequest, DecomposeResponse


router = APIRouter(prefix="/api", tags=["decompose"])


@router.post("/decompose", response_model=DecomposeResponse)
def decompose_api(request: DecomposeRequest) -> DecomposeResponse:
    """Decomposer Agent 调试接口。"""

    result = decompose_question(request.question)

    return DecomposeResponse(
        question=request.question,
        result=result,
    )