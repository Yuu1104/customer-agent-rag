# 基于 Agentic RAG 的多模态客服智能体系统

面向产品售后客服场景的 Agentic RAG 应用。系统基于图文产品手册知识库，支持产品路由、多意图拆解、BM25 + 向量混合检索、RRF 融合排序、轻量 Reranker 精排、证据约束回答生成、Verifier 校验、检索调试和 CSV 批量评估。

## 1. 项目背景

售后客服问题通常存在多产品、多语言、多意图和表达不规范等特点。直接让大模型回答容易出现跨产品误答、无依据售后承诺和多问题漏答。本项目将产品手册切分为带 metadata 的知识片段，并通过 Agentic RAG 流程约束回答来源，提升回答可解释性和低幻觉能力。

## 2. 核心功能

- 单条客服问答：输入用户问题，输出回答、证据、路由结果和校验结果。
- 产品路由与语言识别：Router Agent 识别 `product`、`language`、`question_type`。
- 多意图拆解：Decomposer Agent 将复杂问题拆成多个子问题。
- 混合检索：BM25 关键词检索 + Chroma 向量检索。
- RRF 融合排序：统一融合关键词召回和语义召回。
- Reranker 精排：对候选证据进行轻量重排。
- 证据约束回答：Answer Agent 只能基于 sources 回答。
- Verifier 校验：检查回答完整性、证据支撑和幻觉风险。
- 检索调试页：展示 BM25、Vector、RRF、Reranker 四阶段结果。
- 图片证据展示：展示 chunk 关联的手册图片。
- CSV 批量处理：用于抽样评估和错误分析。

## 3. 技术栈

- 后端：Python、FastAPI、Pydantic、Pandas
- 检索：BM25、ChromaDB、Dense Embedding、RRF、轻量 Reranker
- 前端：Vue 3、TypeScript、Vite、Element Plus
- 数据：产品手册文本 chunk、metadata、手册图片路径
- LLM：OpenAI-compatible API，支持 `USE_MOCK_LLM=true` 本地 mock 模式

## 4. 系统架构

```mermaid
flowchart LR
    U["用户 User"] --> FE["Vue3 前端"]
    FE --> CHAT["POST /api/chat"]
    FE --> DEBUG["POST /api/hybrid_retrieve"]
    FE --> BATCH["POST /api/batch"]
    CHAT --> LOOP["Agentic RAG Workflow"]
    BATCH --> LOOP
    DEBUG --> RETRIEVE["Retrieval Debug Service"]
    LOOP --> ROUTER["Router Agent"]
    ROUTER --> DECOMP["Decomposer Agent"]
    DECOMP --> HYBRID["Hybrid Retriever"]
    HYBRID --> BM25["BM25 Index"]
    HYBRID --> VECTOR["Chroma Vector DB"]
    HYBRID --> RRF["RRF Fusion"]
    RRF --> RERANK["Reranker"]
    RERANK --> ANSWER["Answer Agent"]
    ANSWER --> VERIFY["Verifier Agent"]
    VERIFY --> FE
    VECTOR --> KB["Text Chunks + Metadata"]
    KB --> IMG["Manual Images"]
```

## 5. Agentic RAG 工作流

```mermaid
flowchart TD
    Q["User Question"] --> R["Router Agent<br/>识别 language/product/question_type"]
    R --> D{"need_decompose?"}
    D -- yes --> DEC["Decomposer Agent<br/>拆解 sub_questions"]
    D -- no --> ONE["Use original question"]
    DEC --> RET["Hybrid Retrieval"]
    ONE --> RET
    RET --> B["BM25 Keyword Search"]
    RET --> V["Vector Semantic Search"]
    B --> F["RRF Fusion"]
    V --> F
    F --> RR["Reranker"]
    RR --> CTX["Top-k Evidence Context"]
    CTX --> A["Answer Agent<br/>证据约束生成"]
    A --> VF["Verifier Agent<br/>检查完整性和幻觉"]
    VF --> S{"need_fallback?"}
    S -- yes --> SAFE["Safe Answer"]
    S -- no --> FINAL["Final Answer"]
    SAFE --> FINAL
```

## 6. 页面展示

已有截图位于 `docs/screenshots/`：

- `chat`：客服问答页，展示回答、证据、路由、子问题和校验结果。
- `retrieve`：检索调试页，展示 BM25、Vector、RRF、Reranker 结果。
- `batch`：批量处理页，支持 CSV 上传和结果下载。

## 7. 接口说明

详细说明见 [docs/api.md](docs/api.md)。

核心接口：

| 接口 | 方法 | 作用 |
|---|---|---|
| `/health` | GET | 健康检查 |
| `/api/chat` | POST | 单条 Agentic RAG 客服问答 |
| `/api/hybrid_retrieve` | POST | 检索调试，返回多阶段结果 |
| `/api/bm25_retrieve` | POST | BM25 单路检索调试 |
| `/api/retrieve` | POST | 向量检索调试 |
| `/api/route` | POST | Router Agent 调试 |
| `/api/decompose` | POST | Decomposer Agent 调试 |
| `/api/batch` | POST | CSV 批量处理 |

## 8. 运行方式

后端：

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set USE_MOCK_LLM=true
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

如果需要真实模型回答，在 `backend/.env` 中配置：

```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=your_openai_compatible_base_url
LLM_MODEL=your_model
```

前端：

```bash
cd frontend
npm install
npm run dev
```

默认访问：

- 前端：`http://127.0.0.1:5173`
- 后端 Swagger：`http://127.0.0.1:8000/docs`

## 9. 评估结果

评估材料位于 `docs/evaluation/`：

- `eval_cases_day19.csv`：30 条抽样评估集
- `eval_labeled_day19.csv`：人工标注模板
- `eval_summary.md`：评估指标摘要
- `evaluation_error_analysis.md`：错误分析记录
- `eval_summary_day20.md`：Day19 -> Day20 优化记录

当前已完成评估集和标注模板。完成人工标注后运行：

```bash
python backend/scripts/analyze_eval.py
```

脚本会统计产品识别准确率、Top-k 证据命中率、回答完整率、证据支撑率、语言一致率和错误类型分布。

## 10. 项目亮点

- 完整 Agentic RAG 链路：Router -> Decomposer -> Retriever -> Reranker -> Answer -> Verifier。
- 可解释检索链路：前端可观察 BM25、Vector、RRF、Reranker 四阶段结果。
- 低幻觉约束：回答必须基于 sources，Verifier 对无依据售后承诺标记高风险。
- 批量评估闭环：支持 CSV 批量处理、人工标注和指标统计。
- 前后端完整演示：FastAPI 接口 + Vue3 页面 + 图片证据展示。

## 11. 后续优化

- 接入通用售后政策库，覆盖退换货、发票、运费、保修等问题。
- 对原始手册编码异常进行清洗修复，提升中文检索和生成质量。
- 将图片 caption 入库，让图片证据参与检索和回答。
- 替换轻量规则 Reranker 为真实 Cross-Encoder / BGE Reranker。
- 增加 Docker 部署、异步批处理队列和自动化评估报告。

## 12. 简历与面试

中文/英文简历描述和 3 分钟项目讲解稿见 [docs/resume_and_interview.md](docs/resume_and_interview.md)。
