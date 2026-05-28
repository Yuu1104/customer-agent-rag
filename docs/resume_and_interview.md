# 简历与面试材料

## 中文简历描述

项目名称：基于 Agentic RAG 的多模态客服智能体系统

项目描述：

面向产品售后客服场景，设计并实现一个基于图文产品手册知识库的 Agentic RAG 智能体系统。系统通过产品路由、复杂问题拆解、BM25 + 向量混合检索、RRF 融合排序、Reranker 精排、证据约束生成和 Verifier 校验机制，实现多产品客服问题的知识定位、低幻觉回答生成和批量评估。

项目职责：

1. 构建产品手册知识库，对中英文手册进行清洗、chunk 切分、metadata 标注和向量化入库。
2. 设计 BM25 + Dense Embedding 混合检索方案，并使用 RRF 融合排序提升召回稳定性。
3. 引入轻量 Reranker 对候选知识片段进行精排，提高最终上下文相关性。
4. 实现 Router Agent 完成语言识别、产品识别和任务类型路由，减少跨产品误召回。
5. 实现 Decomposer Agent 对多意图客服问题进行拆解，并支持逐项回答。
6. 实现 Answer Agent 的证据约束生成，降低 LLM 自由发挥导致的幻觉风险。
7. 实现 Verifier Agent 检查回答完整性、证据支撑性和幻觉风险。
8. 使用 FastAPI 封装 `/api/chat`、`/api/hybrid_retrieve`、`/api/batch` 等接口，并基于 Vue3 + Element Plus 实现问答页、检索调试页和批量处理页。
9. 构建 30 条抽样评估集，从产品识别、证据命中、回答完整性和幻觉风险等维度进行人工评估与错误分析。

## English Resume Description

Project: Agentic RAG Customer Service Assistant

Built an Agentic RAG-based customer service assistant for product after-sales support. The system integrates product routing, query decomposition, BM25 and dense vector hybrid retrieval, RRF fusion, reranking, evidence-grounded answer generation, and answer verification to reduce hallucinations and improve explainability.

Key Contributions:

- Built a product manual knowledge base with text chunks, metadata, and image paths.
- Implemented hybrid retrieval with BM25, vector search, RRF fusion, and reranking.
- Designed Router and Decomposer agents for product classification and multi-intent query decomposition.
- Developed an evidence-constrained Answer Agent and a Verifier Agent to check completeness and hallucination risk.
- Exposed FastAPI endpoints and built Vue3 pages for chat, retrieval debugging, and CSV batch processing.
- Created an evaluation set and analyzed errors across product routing, evidence retrieval, answer completeness, and hallucination risk.

## 3 分钟面试讲解稿

这个项目面向产品售后客服场景。传统大模型直接回答容易出现跨产品误答、无依据承诺和多问题漏答，所以我做了一个基于图文产品手册知识库的 Agentic RAG 系统。

系统流程是：用户输入问题后，Router Agent 先判断语言、产品和问题类型；如果是多意图问题，Decomposer Agent 会拆成多个子问题。之后系统使用 BM25 和向量检索分别召回候选 chunk，再用 RRF 做融合排序，并通过 Reranker 精排得到最终证据。Answer Agent 只能基于这些证据生成回答，最后 Verifier Agent 检查是否回答完整、是否有证据支撑、是否存在幻觉风险。

工程上我使用 FastAPI 封装了 `/api/chat`、`/api/hybrid_retrieve` 和 `/api/batch` 接口。前端使用 Vue3 和 Element Plus 实现了客服问答页、检索调试页和批量处理页。其中检索调试页可以分别展示 BM25、Vector、RRF 和 Reranker 四个阶段的结果，用于解释最终证据是如何被选中的。批量处理页支持上传 CSV 并导出结果，便于后续评估和错误分析。

最后我构建了一个抽样评估集，从产品识别、Top-k 证据命中、回答完整性、证据支撑和幻觉风险等维度进行人工评估，并根据错误分析优化 Router 规则、检索参数和 Answer / Verifier prompt。
