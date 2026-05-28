from __future__ import annotations
 
import re
from collections import Counter
 
import jieba
 
from app.schemas.hybrid_schema import SearchResult
 
 
class SimpleReranker:
    """轻量规则版 Reranker。
 
    这个版本不调用额外模型，主要用于先把工程链路跑通：
    BM25 + Vector -> RRF -> Reranker -> Answer Agent。
 
    它的核心思想：
    1. query 和 chunk text 分词；
    2. 计算关键词重合度；
    3. 结合 RRF 分数；
    4. 得到 rerank_score；
    5. 按 rerank_score 重新排序。
 
    后续可以把这个类替换成 Cross-Encoder / BGE Reranker / LLM Reranker。
    """
 
    def __init__(self) -> None:
        # 简单停用词：这些词本身信息量较低，不适合作为相关性判断依据。
        self.stopwords = {
            "的", "了", "和", "与", "或", "是", "在", "请", "我", "你", "您",
            "怎么", "如何", "什么", "是否", "可以", "需要", "如果", "这个", "那个",
            "a", "an", "the", "to", "of", "and", "or", "is", "are", "do", "does",
            "how", "what", "if", "can", "please",
        }
 
    def _tokenize(self, text: str) -> list[str]:
        """把 query 或 chunk text 切成 token。
 
        中文使用 jieba；英文、型号、故障码通过正则额外保留。
        """
 
        text = text.lower().strip()
        if not text:
            return []
 
        jieba_tokens = list(jieba.cut(text))
        extra_tokens = re.findall(r"[a-zA-Z0-9_\-]+", text)
 
        tokens = []
        for token in jieba_tokens + extra_tokens:
            token = token.strip().lower()
            if not token:
                continue
            if token in self.stopwords:
                continue
            # 过滤单个中文虚词或无意义符号，但保留数字 / 型号。
            if len(token) == 1 and not token.isdigit() and not re.match(r"[a-zA-Z]", token):
                continue
            tokens.append(token)
 
        return tokens
 
    def _keyword_overlap_score(self, query: str, text: str) -> float:
        """计算 query 和 chunk text 的关键词重合度。
 
        返回值在 0 到 1 附近，越大表示 chunk 覆盖 query 关键词越充分。
        """
 
        query_tokens = self._tokenize(query)
        text_tokens = self._tokenize(text)
 
        if not query_tokens or not text_tokens:
            return 0.0
 
        query_counter = Counter(query_tokens)
        text_counter = Counter(text_tokens)
 
        overlap = 0
        for token, query_count in query_counter.items():
            overlap += min(query_count, text_counter.get(token, 0))
 
        # 用 query token 数归一化，表示 query 中多少关键词被 chunk 覆盖。
        return overlap / max(len(query_tokens), 1)
 
    def rerank(
        self,
        query: str,
        candidates: list[SearchResult],
        top_k: int = 5,
    ) -> list[SearchResult]:
        """对 RRF 后的候选结果进行精排。
 
        参数：
            query: 用户问题。
            candidates: RRF ranked_results 或 hybrid_candidates。
            top_k: 最终返回前几个精排结果。
 
        返回：
            reranked_results，按 rerank_score 从高到低排序。
        """
 
        reranked: list[SearchResult] = []
 
        for item in candidates:
            keyword_score = self._keyword_overlap_score(query, item.text)
 
            # RRF 分数来自上一阶段排序；没有则按 0 处理。
            rrf_score = item.rrf_score or 0.0
 
            # 第一版加权策略：
            # - RRF 保留多路检索的排序信息；
            # - keyword_score 增强 query 与 chunk 的直接匹配。
            # 注意：这是教学项目的轻量规则版，不等同于真实 Cross-Encoder 分数。
            rerank_score = 0.6 * rrf_score + 0.4 * keyword_score
 
            # Pydantic 对象通常可直接复制更新；兼容 v1 / v2。
            if hasattr(item, "model_copy"):
                new_item = item.model_copy(update={"rerank_score": float(rerank_score)})
            else:
                data = item.dict()
                data["rerank_score"] = float(rerank_score)
                new_item = SearchResult(**data)
 
            reranked.append(new_item)
 
        reranked.sort(key=lambda x: x.rerank_score or 0.0, reverse=True)
        return reranked[:top_k]
 
 
_reranker: SimpleReranker | None = None
 
 
def get_reranker() -> SimpleReranker:
    """获取 Reranker 单例，避免每次请求都重新初始化。"""
 
    global _reranker
 
    if _reranker is None:
        _reranker = SimpleReranker()
 
    return _reranker
