# Day19 Agentic RAG 错误分析记录

## 1. 评估范围

- 样例数量：30 条
- 覆盖类型：中文产品问答、英文问答、故障排查、通用售后、多意图复杂问题
- 测试接口：`/api/batch`，必要时结合 `/api/hybrid_retrieve` 定位检索问题

## 2. 核心指标

运行 `backend/scripts/analyze_eval.py` 后，将 `docs/evaluation/eval_summary.md` 中的指标同步到这里。

- 产品识别准确率：待标注
- Top-k 证据命中率：待标注
- 回答完整率：待标注
- 证据支撑率：待标注
- 语言一致率：待标注

## 3. 主要错误类型

| 错误类型 | 数量 | 典型案例 | 初步原因 | Day20 优化方向 |
|---|---:|---|---|---|
| router_error | 待统计 |  | 产品关键词或英文别名覆盖不足 | 补充产品别名和规则词表 |
| retrieval_miss | 待统计 |  | 关键词召回不足或产品/语言过滤过严 | 调整 top_k、BM25/Vector 候选数量 |
| answer_incomplete | 待统计 |  | 多意图问题漏答 | 强化 Decomposer 和 Answer Prompt |
| hallucination | 待统计 |  | 证据不足时仍然确定性回答 | 强化 Answer Prompt 和 Verifier |
| language_error | 待统计 |  | 英文问题回答成中文 | 显式传递 language 并约束输出语言 |

## 4. 典型错误案例

### Case D19_XXX

问题：

系统输出：

错误类型：

原因分析：

改进方案：

## 5. Day20 优化优先级

1. 优先修复影响最多的错误类型。
2. 优先修复会导致严重幻觉或跨产品误答的错误。
3. 最后优化表达自然度和页面展示细节。
