from __future__ import annotations

from app.agents.answer_agent import generate_grounded_answer
from app.agents.decomposer_agent import decompose_question
from app.agents.router_agent import route_question
from app.agents.verifier_agent import verify_answer
from app.schemas.chat_schema import ChatResponse, ChatSource
from app.services.hybrid_service import hybrid_retrieve_debug


def _route_to_dict(route) -> dict:
    if hasattr(route, "model_dump"):
        return route.model_dump()
    return route.dict()


def _safe_answer(language: str | None, reason: str) -> str:
    if language == "en":
        return (
            "Based on the current knowledge base, I cannot confirm this reliably. "
            f"Reason: {reason}"
        )
    return f"根据当前知识库，暂时无法可靠确认该问题。原因：{reason}"


def _search_result_to_chat_source(item) -> ChatSource:
    metadata = dict(item.metadata or {})
    metadata["source"] = item.source
    metadata["bm25_score"] = item.bm25_score
    metadata["vector_score"] = item.vector_score
    metadata["rrf_score"] = item.rrf_score
    metadata["rerank_score"] = item.rerank_score

    return ChatSource(
        chunk_id=item.chunk_id,
        text=item.text,
        metadata=metadata,
        distance=item.distance,
        score=item.score,
        rrf_score=item.rrf_score,
        rerank_score=item.rerank_score,
        source=item.source,
    )


def chat_with_rag(
    question: str,
    product: str | None = None,
    language: str | None = None,
    top_k: int = 5,
) -> ChatResponse:
    route = route_question(question)
    route_dict = _route_to_dict(route)

    need_decompose = bool(getattr(route, "need_decompose", False))
    if need_decompose:
        decompose_result = decompose_question(question)
        sub_questions = decompose_result.sub_questions
    else:
        sub_questions = [question]

    final_product = product or getattr(route, "product", None)
    final_language = language or getattr(route, "language", None)

    if getattr(route, "question_type", None) == "general_policy" and not getattr(route, "need_rag", True):
        answer = _safe_answer(final_language, "当前项目没有接入通用售后政策库。")
        verify = verify_answer(question, answer, [], sub_questions)
        return ChatResponse(
            question=question,
            answer=answer,
            sources=[],
            product=final_product,
            language=final_language,
            route=route_dict,
            sub_questions=sub_questions,
            verify=verify,
        )

    if final_product is None:
        answer = _safe_answer(final_language, "无法判断用户咨询的产品类型，请补充产品名称或型号。")
        verify = verify_answer(question, answer, [], sub_questions)
        return ChatResponse(
            question=question,
            answer=answer,
            sources=[],
            product=final_product,
            language=final_language,
            route=route_dict,
            sub_questions=sub_questions,
            verify=verify,
        )

    hybrid_response = hybrid_retrieve_debug(
        query=question,
        product=final_product,
        language=final_language,
        top_k=top_k,
    )

    selected_results = (
        hybrid_response.reranked_results
        or hybrid_response.ranked_results
        or hybrid_response.hybrid_candidates
    )

    sources = [_search_result_to_chat_source(item) for item in selected_results[:top_k]]

    if not sources:
        answer = _safe_answer(final_language, "没有检索到足够相关的手册证据。")
        verify = verify_answer(question, answer, sources, sub_questions)
        return ChatResponse(
            question=question,
            answer=answer,
            sources=sources,
            product=final_product,
            language=final_language,
            route=route_dict,
            sub_questions=sub_questions,
            verify=verify,
        )

    answer = generate_grounded_answer(
        question=question,
        sources=sources,
        language=final_language,
        sub_questions=sub_questions,
    )

    verify = verify_answer(
        question=question,
        answer=answer,
        sources=sources,
        sub_questions=sub_questions,
    )

    if verify.need_fallback:
        answer = _safe_answer(final_language, "回答校验未通过，存在较高幻觉风险。")

    return ChatResponse(
        question=question,
        answer=answer,
        sources=sources,
        product=final_product,
        language=final_language,
        route=route_dict,
        sub_questions=sub_questions,
        verify=verify,
    )
