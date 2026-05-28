from __future__ import annotations

from app.schemas.chat_schema import ChatSource
from app.schemas.verify_schema import VerifyResult


UNCERTAIN_PHRASES = [
    "无法确认",
    "暂时无法确认",
    "没有检索到",
    "证据不足",
    "当前手册证据",
    "could not find",
    "not enough evidence",
    "insufficient evidence",
]


UNSUPPORTED_COMMITMENT_PHRASES = [
    "可以退款",
    "可以退货",
    "可以换新",
    "一定能解决",
    "保证",
    "免费维修",
    "上门维修",
    "七天无理由",
    "7天无理由",
    "refund is available",
    "free repair",
    "replacement is available",
    "guaranteed",
]


def _contains_uncertainty(answer: str) -> bool:
    lower = answer.lower()
    return any(phrase.lower() in lower for phrase in UNCERTAIN_PHRASES)


def _has_step_like_answer(answer: str) -> bool:
    markers = ["1.", "2.", "第一", "第二", "步骤", "- ", "（1）", "①", "②"]
    return any(marker in answer for marker in markers)


def _contains_unsupported_commitment(answer: str, sources: list[ChatSource]) -> bool:
    lower_answer = answer.lower()
    if not any(phrase.lower() in lower_answer for phrase in UNSUPPORTED_COMMITMENT_PHRASES):
        return False

    source_text = "\n".join(source.text for source in sources).lower()
    return not any(phrase.lower() in source_text for phrase in UNSUPPORTED_COMMITMENT_PHRASES)


def verify_answer(
    question: str,
    answer: str,
    sources: list[ChatSource],
    sub_questions: list[str] | None = None,
) -> VerifyResult:
    issues: list[str] = []
    sub_questions = sub_questions or [question]

    grounded = len(sources) > 0
    if not grounded:
        issues.append("没有检索证据，回答缺少 grounding。")

    answered_all = True
    if len(sub_questions) >= 2 and (len(answer.strip()) < 40 or not _has_step_like_answer(answer)):
        answered_all = False
        issues.append("用户问题包含多个子问题，但回答可能没有逐项覆盖。")

    hallucination_risk = "low"
    need_fallback = False

    if _contains_unsupported_commitment(answer, sources):
        hallucination_risk = "high"
        need_fallback = True
        grounded = False
        issues.append("回答中出现 sources 未支持的售后承诺。")
    elif not grounded and not _contains_uncertainty(answer):
        hallucination_risk = "high"
        need_fallback = True
        issues.append("没有证据但回答较肯定，存在较高幻觉风险。")
    elif not grounded or not answered_all:
        hallucination_risk = "medium"

    return VerifyResult(
        answered_all=answered_all,
        grounded=grounded,
        hallucination_risk=hallucination_risk,
        need_fallback=need_fallback,
        issues=issues,
    )
