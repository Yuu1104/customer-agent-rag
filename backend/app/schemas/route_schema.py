from pydantic import BaseModel, Field
from typing import Literal
 
 
# 语言类型。
# zh: 中文；en: 英文；mixed: 中英混合；unknown: 无法判断。
LanguageType = Literal["zh", "en", "mixed", "unknown"]
 
 
# 问题类型。
# manual_qa: 产品使用类问题
# troubleshooting: 故障排查类问题
# general_policy: 通用售后政策问题
# unclear: 信息不足或无法判断
QuestionType = Literal["manual_qa", "troubleshooting", "general_policy", "unclear"]
 
 
class RouteRequest(BaseModel):
    """Router Agent 的请求体。"""
 
    question: str = Field(..., description="用户原始问题")
 
 
class RouteResult(BaseModel):
    """Router Agent 的结构化输出。"""
 
    language: LanguageType
    product: str | None = Field(default=None, description="产品标签，无法识别时为 None")
    question_type: QuestionType
    need_rag: bool
    need_decompose: bool
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str = Field(default="", description="简短说明路由依据")
 
 
class RouteResponse(BaseModel):
    """/api/route 的响应体。"""
 
    question: str
    route: RouteResult
