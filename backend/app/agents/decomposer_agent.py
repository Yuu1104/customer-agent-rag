from __future__ import annotations

import re

from app.schemas.decompose_schema import DecomposeResult


# 用于拆分问题的标点
SPLIT_PATTERNS = [
    r"[？?]",      # 中文问号 / 英文问号
    r"[；;]",      # 中文分号 / 英文分号
]

# 用于识别多个诉求的连接词
CONNECTOR_PATTERNS = ["另外", "还有", "并且", "同时", "以及"]


def _clean_sub_question(text: str) -> str:
    """清洗拆出来的子问题。"""

    text = text.strip()
    text = re.sub(r"\s+", " ", text)

    # 去掉子问题开头的连接词
    for prefix in ["另外", "还有", "并且", "同时", "以及", "and"]:
        if text.startswith(prefix):
            text = text[len(prefix):].strip()

    return text


def _ensure_question_mark(text: str, original_question: str) -> str:
    """给子问题补问号，便于前端展示和后续回答。"""

    if not text:
        return text

    if text.endswith(("？", "?", "。", ".", "！", "!")):
        return text

    # 如果原问题包含中文，就补中文问号
    if re.search(r"[\u4e00-\u9fff]", original_question):
        return text + "？"

    return text + "?"


def decompose_question(question: str) -> DecomposeResult:
    """规则版 Decomposer Agent。

    输入一个用户原始问题，输出拆解后的子问题列表。
    第一版不调用 LLM，只用规则拆分，保证稳定、可解释、方便测试。
    """

    raw_question = question.strip()

    if not raw_question:
        return DecomposeResult(
            sub_questions=[],
            need_decompose=False,
            reason="empty question",
        )

    normalized = raw_question

    # 把中文连接词统一替换成分号，方便后面拆分
    for connector in CONNECTOR_PATTERNS:
        normalized = normalized.replace(connector, "；")

    # 英文 and 也作为拆分信号
    normalized = re.sub(r"\s+and\s+", "；", normalized, flags=re.IGNORECASE)

    split_regex = "|".join(SPLIT_PATTERNS)
    parts = re.split(split_regex, normalized)

    sub_questions: list[str] = []

    for part in parts:
        cleaned = _clean_sub_question(part)

        # 太短的片段不要保留，避免误拆
        if len(cleaned) < 2:
            continue

        sub_questions.append(_ensure_question_mark(cleaned, raw_question))

    # 去重，避免重复子问题
    deduped: list[str] = []
    seen: set[str] = set()

    for sub_q in sub_questions:
        if sub_q not in seen:
            deduped.append(sub_q)
            seen.add(sub_q)

    # 如果最终只有一个问题，就认为不需要拆解
    if len(deduped) <= 1:
        return DecomposeResult(
            sub_questions=[raw_question],
            need_decompose=False,
            reason="未检测到稳定的多问题结构，保留原问题",
        )

    return DecomposeResult(
        sub_questions=deduped,
        need_decompose=True,
        reason="根据问号、分号或连接词拆分为多个子问题",
    )