import json
from pathlib import Path
from typing import Any

import requests


BASE_URL = "http://127.0.0.1:8000"

# 当前文件在 backend/scripts/ 下
# parents[2] 指向项目根目录 customer-agent-rag/
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CASE_FILE = PROJECT_ROOT / "data" / "eval" / "day8_route_test_cases.jsonl"
OUTPUT_FILE = PROJECT_ROOT / "data" / "outputs" / "day8_route_eval_results.jsonl"


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """读取 jsonl 测试样例。"""

    cases: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            cases.append(json.loads(line))

    return cases


def post_route(question: str) -> dict[str, Any]:
    """请求 /api/route 接口。"""

    response = requests.post(
        f"{BASE_URL}/api/route",
        json={"question": question},
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def main() -> None:
    """批量测试 Router Agent。"""

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    cases = read_jsonl(CASE_FILE)

    total = len(cases)

    language_ok = 0
    product_ok = 0
    question_type_ok = 0

    with OUTPUT_FILE.open("w", encoding="utf-8") as out:
        for case in cases:
            result = post_route(case["question"])
            route = result["route"]

            is_language_ok = route["language"] == case["expected_language"]
            is_product_ok = route["product"] == case["expected_product"]
            is_question_type_ok = route["question_type"] == case["expected_question_type"]

            language_ok += int(is_language_ok)
            product_ok += int(is_product_ok)
            question_type_ok += int(is_question_type_ok)

            record = {
                "id": case["id"],
                "question": case["question"],
                "expected_language": case["expected_language"],
                "expected_product": case["expected_product"],
                "expected_question_type": case["expected_question_type"],
                "actual_language": route["language"],
                "actual_product": route["product"],
                "actual_question_type": route["question_type"],
                "need_rag": route["need_rag"],
                "need_decompose": route["need_decompose"],
                "confidence": route["confidence"],
                "reason": route["reason"],
                "language_ok": is_language_ok,
                "product_ok": is_product_ok,
                "question_type_ok": is_question_type_ok,
            }

            out.write(json.dumps(record, ensure_ascii=False) + "\n")

            print(
                f'{case["id"]}: '
                f'language={route["language"]}({is_language_ok}), '
                f'product={route["product"]}({is_product_ok}), '
                f'question_type={route["question_type"]}({is_question_type_ok})'
            )

    print("-" * 60)
    print(f"Total: {total}")
    print(f"language accuracy: {language_ok}/{total}")
    print(f"product accuracy: {product_ok}/{total}")
    print(f"question_type accuracy: {question_type_ok}/{total}")
    print(f"Saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()