from __future__ import annotations

from app.llm.llm_client import generate_answer
from app.schemas.chat_schema import ChatSource


def _format_context(sources: list[ChatSource]) -> str:
    context_parts: list[str] = []

    for index, source in enumerate(sources, start=1):
        manual_name = source.metadata.get("manual_name", "未知手册")
        section_title = source.metadata.get("section_title", "未知章节")
        source_type = source.metadata.get("source", "unknown")

        context_parts.append(
            f"[证据 {index}]\n"
            f"chunk_id: {source.chunk_id}\n"
            f"manual_name: {manual_name}\n"
            f"section_title: {section_title}\n"
            f"source_type: {source_type}\n"
            f"text: {source.text}\n"
        )

    return "\n".join(context_parts)


def _format_sub_questions(sub_questions: list[str]) -> str:
    if not sub_questions:
        return "无"
    return "\n".join(f"{index}. {question}" for index, question in enumerate(sub_questions, start=1))


def generate_grounded_answer(
    question: str,
    sources: list[ChatSource],
    language: str | None = None,
    sub_questions: list[str] | None = None,
) -> str:
    sub_questions = sub_questions or [question]
    context = _format_context(sources)
    sub_questions_text = _format_sub_questions(sub_questions)

    if language == "en":
        language_instruction = "Answer in English."
        insufficient_evidence = 'If the evidence is insufficient, explicitly say "The current manual evidence is insufficient."'
    else:
        language_instruction = "请使用中文回答。"
        insufficient_evidence = "如果证据不足，请明确说明“当前手册证据不足”。"

    system_prompt = (
        "你是一个严谨的产品售后客服助手。必须严格依据给定手册证据回答，"
        "不要引入证据中没有的退款、换新、保修、上门维修等售后承诺。"
        "如果证据不足，要保守说明，并建议用户补充型号或联系人工客服。"
    )

    user_prompt = f"""
用户原始问题：
{question}

拆解后的子问题：
{sub_questions_text}

检索证据：
{context}

回答要求：
1. {language_instruction}
2. 只能使用上面的证据回答，不要编造证据外的内容。
3. {insufficient_evidence}
4. 如果存在多个子问题，必须逐项覆盖，不要漏答。
5. 如果是操作或故障排查问题，请用清晰的步骤回答。
6. 不要承诺退款、换新、保修、上门维修等 context 中没有的信息。
""".strip()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    return generate_answer(messages)
