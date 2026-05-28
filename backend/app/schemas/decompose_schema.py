from pydantic import BaseModel, Field


class DecomposeRequest(BaseModel):
    """Decomposer Agent 的请求体。"""

    question: str = Field(..., description="用户原始问题")


class DecomposeResult(BaseModel):
    """Decomposer Agent 的结构化输出。"""

    sub_questions: list[str] = Field(
        default_factory=list,
        description="拆解后的子问题列表",
    )
    need_decompose: bool = Field(
        default=False,
        description="是否发生了实际拆解",
    )
    reason: str = Field(
        default="",
        description="简短说明拆解依据",
    )


class DecomposeResponse(BaseModel):
    """/api/decompose 的响应体。"""

    question: str
    result: DecomposeResult