from __future__ import annotations

import io
from typing import Any

import pandas as pd

from app.services.chat_service import chat_with_rag


def _to_dict(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, dict):
        return value
    return {}


def run_single_chat(question: str) -> dict[str, Any]:
    result = chat_with_rag(question=question, top_k=5)
    if hasattr(result, "model_dump"):
        return result.model_dump()
    if isinstance(result, dict):
        return result
    return {
        "answer": getattr(result, "answer", ""),
        "product": getattr(result, "product", ""),
        "language": getattr(result, "language", ""),
        "route": _to_dict(getattr(result, "route", None)),
        "verify": _to_dict(getattr(result, "verify", None)),
    }


def process_batch_csv(file_bytes: bytes) -> bytes:
    df = pd.read_csv(io.BytesIO(file_bytes), encoding="utf-8-sig")

    if "question" not in df.columns:
        raise ValueError("CSV 文件必须包含 question 字段")

    rows: list[dict[str, Any]] = []

    for index, row in df.iterrows():
        qid = row.get("id", index + 1)
        question = str(row.get("question", "")).strip()

        if not question or question.lower() == "nan":
            rows.append(
                {
                    "id": qid,
                    "question": "",
                    "answer": "",
                    "product": "",
                    "language": "",
                    "hallucination_risk": "",
                    "error": "empty question",
                }
            )
            continue

        try:
            result = run_single_chat(question)
            route = _to_dict(result.get("route"))
            verify = _to_dict(result.get("verify"))

            rows.append(
                {
                    "id": qid,
                    "question": question,
                    "answer": result.get("answer", ""),
                    "product": result.get("product") or route.get("product", ""),
                    "language": result.get("language") or route.get("language", ""),
                    "hallucination_risk": verify.get("hallucination_risk", ""),
                    "error": "",
                }
            )
        except Exception as exc:
            rows.append(
                {
                    "id": qid,
                    "question": question,
                    "answer": "",
                    "product": "",
                    "language": "",
                    "hallucination_risk": "",
                    "error": str(exc),
                }
            )

    output = io.StringIO()
    pd.DataFrame(rows).to_csv(output, index=False, encoding="utf-8-sig")
    return output.getvalue().encode("utf-8-sig")
