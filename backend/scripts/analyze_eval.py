from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
EVAL_FILE = PROJECT_ROOT / "docs" / "evaluation" / "eval_labeled_day19.csv"
OUT_FILE = PROJECT_ROOT / "docs" / "evaluation" / "eval_summary.md"


def rate(df: pd.DataFrame, column: str) -> float:
    if column not in df.columns or len(df) == 0:
        return 0.0
    values = pd.to_numeric(df[column], errors="coerce").dropna()
    if values.empty:
        return 0.0
    return float(values.mean())


def main() -> None:
    if not EVAL_FILE.exists():
        raise FileNotFoundError(f"找不到评估文件：{EVAL_FILE}")

    df = pd.read_csv(EVAL_FILE, encoding="utf-8-sig")
    metrics = {
        "产品识别准确率": rate(df, "product_correct"),
        "Top-k 证据命中率": rate(df, "evidence_hit"),
        "回答完整率": rate(df, "answer_complete"),
        "证据支撑率": rate(df, "grounded"),
        "语言一致率": rate(df, "language_consistent"),
    }

    error_counts = df.get("error_type", pd.Series(dtype=str)).fillna("none")
    error_counts = error_counts.replace("", "unlabeled").value_counts()

    lines = [
        "# Day19 Agentic RAG 评估摘要",
        "",
        f"评估样例数：{len(df)}",
        "",
        "## 一、核心指标",
        "",
    ]
    for name, value in metrics.items():
        lines.append(f"- {name}: {value:.2%}")

    lines.extend(["", "## 二、错误类型统计", ""])
    for error_type, count in error_counts.items():
        lines.append(f"- {error_type}: {count}")

    lines.extend(
        [
            "",
            "## 三、结论",
            "",
            "请根据错误类型占比，决定下一轮优先优化 Router、Retriever、Answer Prompt 还是 Verifier。",
        ]
    )

    OUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已生成：{OUT_FILE}")


if __name__ == "__main__":
    main()
