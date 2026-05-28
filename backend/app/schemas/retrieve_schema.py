from typing import Any

from pydantic import BaseModel, Field


class RetrieveRequest(BaseModel):
    query: str = Field(..., min_length=1, description="用户问题或检索 query")
    product: str | None = Field(default=None, description="产品标签，例如 air_conditioner、camera")
    language: str | None = Field(default=None, description="语言标签，例如 zh、en")
    top_k: int = Field(default=5, ge=1, le=20, description="返回的检索结果数量")


class RetrieveResult(BaseModel):
    chunk_id: str
    text: str
    metadata: dict[str, Any]
    distance: float


class RetrieveResponse(BaseModel):
    query: str
    product: str | None = None
    language: str | None = None
    top_k: int
    results: list[RetrieveResult]