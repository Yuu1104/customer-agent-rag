# Day19 Agentic RAG 评估摘要

当前文件是评估摘要占位版。完成 `eval_labeled_day19.csv` 人工标注后，运行：

```bash
python backend/scripts/analyze_eval.py
```

脚本会根据标注结果覆盖生成本文件。

## 待统计指标

- 产品识别准确率
- Top-k 证据命中率
- 回答完整率
- 证据支撑率
- 语言一致率

## 当前已完成准备

- 已创建 30 条评估样例。
- 已创建人工标注模板。
- 已补充错误分析模板。
