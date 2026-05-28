# API 说明

后端服务基于 FastAPI，默认本地地址为 `http://127.0.0.1:8000`。

## GET /health

健康检查接口，用于确认后端服务是否启动。

响应示例：

```json
{
  "status": "ok",
  "version": "0.1.0",
  "message": "Agentic RAG Customer Service API is running."
}
```

## POST /api/chat

单条 Agentic RAG 客服问答接口，对应前端 Chat 页面。

请求体：

```json
{
  "question": "空调遥控器怎么装电池？",
  "product": null,
  "language": null,
  "top_k": 5
}
```

核心响应字段：

| 字段 | 说明 |
|---|---|
| `answer` | Answer Agent 生成的证据约束回答 |
| `sources` | 最终进入回答上下文的证据片段 |
| `product` | Router 或用户指定的产品标签 |
| `language` | Router 或用户指定的语言 |
| `route` | Router Agent 的结构化结果 |
| `sub_questions` | Decomposer Agent 拆解后的子问题 |
| `verify` | Verifier Agent 的完整性、证据支撑和幻觉风险校验 |

## POST /api/hybrid_retrieve

检索调试接口，对应前端 Retrieve Debug 页面。该接口不生成最终回答，主要用于观察检索链路。

请求体：

```json
{
  "query": "发电机无法启动，我应该检查哪些地方？",
  "product": "generator",
  "language": "zh",
  "top_k": 5
}
```

核心响应字段：

| 字段 | 说明 |
|---|---|
| `bm25_results` | BM25 关键词检索结果 |
| `vector_results` | Chroma 向量检索结果 |
| `hybrid_candidates` | BM25 与向量结果合并去重后的候选 |
| `ranked_results` | RRF 融合排序结果 |
| `reranked_results` | 轻量 Reranker 精排结果 |

## POST /api/bm25_retrieve

只执行 BM25 检索，用于单独排查关键词召回问题。

## POST /api/retrieve

只执行向量检索，用于单独排查语义召回和向量库加载问题。

## POST /api/route

Router Agent 调试接口，返回语言、产品、问题类型、是否需要 RAG、是否需要拆解。

## POST /api/decompose

Decomposer Agent 调试接口，返回拆解后的子问题列表。

## POST /api/batch

CSV 批量处理接口，对应前端 Batch 页面。用于 Day19/Day20 抽样评估。

上传 CSV 至少需要包含 `question` 字段，建议包含 `id` 字段。接口返回 `batch_result.csv`，核心字段包括：

| 字段 | 说明 |
|---|---|
| `id` | 样例编号 |
| `question` | 原始问题 |
| `answer` | 生成回答 |
| `product` | Router 输出产品 |
| `language` | Router 输出语言 |
| `hallucination_risk` | Verifier 输出幻觉风险 |
| `error` | 单条处理异常信息 |

## GET /manual_images/*

手册图片静态资源路径。当前后端会在图片目录存在时挂载 `/manual_images`，前端证据组件可通过该路径展示手册关联图片。
