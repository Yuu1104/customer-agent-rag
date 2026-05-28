from fastapi import APIRouter

from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.chat_service import chat_with_rag


# prefix="/api" 表示这个文件里的接口都以 /api 开头。
# tags=["chat"] 用于 Swagger 页面分组显示。
router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """基础 RAG 问答接口。

    外部调用 POST /api/chat 时，会进入这个函数。
    它不直接写检索和模型调用逻辑，只负责把请求交给 chat_with_rag()。
    """

    return chat_with_rag(
        question=request.question,
        product=request.product,
        language=request.language,
        top_k=request.top_k,
    )
