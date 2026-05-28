from typing import Any
 
from pydantic import BaseModel, Field
 
from app.schemas.verify_schema import VerifyResult
 
 
class ChatSource(BaseModel):
    """聊天回答中的证据来源。"""
 
    chunk_id: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    distance: float | None = None
    score: float | None = None
    rrf_score: float | None = None
    rerank_score: float | None = None
    source: str | None = None
 
 
class ChatRequest(BaseModel):
    """聊天接口请求体。"""
 
    question: str = Field(..., description="用户问题")
    product: str | None = Field(default=None, description="产品标签，不传时由 Router 自动识别")
    language: str | None = Field(default=None, description="语言，不传时由 Router 自动识别")
    top_k: int = Field(default=5, ge=1, le=20, description="最终证据数量")
 
 
class ChatResponse(BaseModel):
    """聊天接口响应体。"""
 
    question: str
    answer: str
    sources: list[ChatSource] = Field(default_factory=list)
    product: str | None = None
    language: str | None = None
 
    # Day8 Router 输出
    route: dict[str, Any] | None = None
 
    # Day9 Decomposer 输出
    sub_questions: list[str] = Field(default_factory=list)
 
    # Day13-14 Verifier 输出
    verify: VerifyResult | None = None
