from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import jieba
from rank_bm25 import BM25Okapi


# 当前文件路径：
# backend/app/rag/bm25_retriever.py
#
# parents[0] = backend/app/rag
# parents[1] = backend/app
# parents[2] = backend
# parents[3] = 项目根目录 customer-agent-rag
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Day4/Day5 之后应该已经生成 chunks.jsonl
CHUNK_FILE = PROJECT_ROOT / "data" / "processed" / "chunks.jsonl"


class BM25Retriever:
    """基于 chunks.jsonl 的 BM25 检索器。

    BM25 可以理解成一种关键词检索算法。
    它更擅长匹配：
    - 产品型号
    - 按钮名称
    - 故障码
    - 固定术语
    - 说明书里的原始词

    向量检索更擅长语义相似。
    BM25 更擅长字面关键词匹配。
    """

    def __init__(self, chunk_file: Path = CHUNK_FILE) -> None:
        self.chunk_file = chunk_file

        # 原始 chunk 数据
        self.chunks: list[dict[str, Any]] = []

        # 分词后的语料
        self.tokenized_corpus: list[list[str]] = []

        # BM25 模型
        self.bm25: BM25Okapi | None = None

        self._load_and_build()

    def _load_and_build(self) -> None:
        """读取 chunks.jsonl，并构建 BM25 索引。"""

        if not self.chunk_file.exists():
            raise FileNotFoundError(
                f"chunks file not found: {self.chunk_file}\n"
                f"请先确认 data/processed/chunks.jsonl 是否存在。"
            )

        chunks: list[dict[str, Any]] = []

        with self.chunk_file.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                chunk = json.loads(line)
                chunks.append(chunk)

        self.chunks = chunks

        # 对每个 chunk 的 text 字段分词
        self.tokenized_corpus = [
            self._tokenize(chunk.get("text", ""))
            for chunk in self.chunks
        ]

        self.bm25 = BM25Okapi(self.tokenized_corpus)

    def _tokenize(self, text: str) -> list[str]:
        """对文本进行分词。

        中文：
            使用 jieba 分词。

        英文/型号/故障码：
            用正则额外提取连续的英文、数字、下划线、连字符。
            这样可以增强型号和故障码的匹配能力。
        """

        text = text.lower().strip()

        # jieba 负责中文分词，也能粗略处理英文
        jieba_tokens = list(jieba.cut(text))

        # 额外保留英文、数字、型号类 token
        extra_tokens = re.findall(r"[a-zA-Z0-9_\-]+", text)

        tokens = jieba_tokens + extra_tokens

        return [
            token.strip()
            for token in tokens
            if token and token.strip()
        ]

    def _get_chunk_metadata(self, chunk: dict[str, Any]) -> dict[str, Any]:
        """兼容不同 chunks.jsonl 格式，统一取 metadata。"""

        metadata = chunk.get("metadata")

        if isinstance(metadata, dict):
            return metadata

        # 如果 chunk 没有 metadata，就从顶层字段补一个 metadata
        return {
            "product": chunk.get("product"),
            "language": chunk.get("language"),
            "manual_name": chunk.get("manual_name"),
            "source_file": chunk.get("source_file"),
            "section_title": chunk.get("section_title"),
        }

    def _get_chunk_product(self, chunk: dict[str, Any]) -> str | None:
        """兼容顶层 product 和 metadata.product。"""

        metadata = self._get_chunk_metadata(chunk)
        return metadata.get("product") or chunk.get("product")

    def _get_chunk_language(self, chunk: dict[str, Any]) -> str | None:
        """兼容顶层 language 和 metadata.language。"""

        metadata = self._get_chunk_metadata(chunk)
        return metadata.get("language") or chunk.get("language")

    def search(
        self,
        query: str,
        product: str | None = None,
        language: str | None = None,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """执行 BM25 检索。"""

        if self.bm25 is None:
            return []

        query_tokens = self._tokenize(query)

        # 如果 query 分词为空，直接返回空结果
        if not query_tokens:
            return []

        # scores 的长度和 self.chunks 一样，每个 chunk 一个 BM25 分数
        scores = self.bm25.get_scores(query_tokens)

        candidates: list[dict[str, Any]] = []

        for idx, score in enumerate(scores):
            chunk = self.chunks[idx]
            metadata = self._get_chunk_metadata(chunk)

            chunk_product = self._get_chunk_product(chunk)
            chunk_language = self._get_chunk_language(chunk)

            # 产品过滤
            if product is not None and chunk_product != product:
                continue

            # 语言过滤
            if language is not None and chunk_language != language:
                continue

            candidates.append(
                {
                    "chunk_id": chunk.get("chunk_id", f"chunk_{idx}"),
                    "text": chunk.get("text", ""),
                    "metadata": metadata,
                    "score": float(score),
                    "distance": None,
                    "source": "bm25",
                }
            )

        # BM25 分数越大越相关，所以倒序排序
        candidates.sort(key=lambda x: x["score"], reverse=True)

        return candidates[:top_k]


# 全局单例，避免每次请求都重新读取 chunks.jsonl 和重建 BM25 索引
_bm25_retriever: BM25Retriever | None = None


def get_bm25_retriever() -> BM25Retriever:
    """获取 BM25Retriever 单例。"""

    global _bm25_retriever

    if _bm25_retriever is None:
        _bm25_retriever = BM25Retriever()

    return _bm25_retriever