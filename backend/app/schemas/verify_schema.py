from pydantic import BaseModel, Field
 
 
class VerifyResult(BaseModel):
    """Verifier Agent 的检查结果。"""
 
    answered_all: bool = Field(default=True, description="是否基本覆盖所有子问题")
    grounded: bool = Field(default=True, description="回答是否有证据支撑")
    hallucination_risk: str = Field(default="low", description="幻觉风险：low/medium/high")
    need_fallback: bool = Field(default=False, description="是否需要降级为安全回答")
    issues: list[str] = Field(default_factory=list, description="发现的问题列表")
