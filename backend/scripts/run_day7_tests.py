"""
Day7 自动测试脚本

作用：
1. 读取 data/eval/day7_test_cases.jsonl 中的测试样例；
2. 对每条样例分别请求 /api/retrieve 和 /api/chat；
3. 把接口返回结果保存到 data/outputs/day7_eval_results.jsonl；
4. 后续你再人工判断 retrieve_hit、answer_grounded、hallucination 等指标。

注意：
这个脚本只负责“批量收集结果”，不负责自动判分。
因为 RAG 评估早期必须人工看 answer 和 sources。
"""

import json
from pathlib import Path
from typing import Any

import requests


# 你的 FastAPI 后端地址。
# 只要 uvicorn 正常启动，一般就是这个地址。
BASE_URL = "http://127.0.0.1:8000"


# 当前脚本路径：
# customer-agent-rag/backend/scripts/run_day7_tests.py
#
# Path(__file__).resolve() 表示当前脚本的绝对路径。
# parents[0] 是 scripts/
# parents[1] 是 backend/
# parents[2] 是 customer-agent-rag/ 项目根目录。
PROJECT_ROOT = Path(__file__).resolve().parents[2]


# 输入文件：你刚刚创建的测试样例文件。
CASE_FILE = PROJECT_ROOT / "data" / "eval" / "day7_test_cases.jsonl"


# 输出文件：脚本跑完后会自动生成。
OUTPUT_FILE = PROJECT_ROOT / "data" / "outputs" / "day7_eval_results.jsonl"


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """
    读取 JSONL 文件。

    JSONL 的特点：
    - 一行就是一个 JSON 对象；
    - 适合存测试样例、日志、模型输出结果；
    - 后续可以一行一行处理，不需要一次性加载复杂大文件。
    """
    cases: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            # 跳过空行
            if not line:
                continue

            cases.append(json.loads(line))

    return cases


def post_json(endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
    """
    向 FastAPI 接口发送 POST 请求。

    endpoint 示例：
    - /api/retrieve
    - /api/chat

    payload 是请求体，也就是 Swagger 里 Request body 的内容。
    """
    url = f"{BASE_URL}{endpoint}"

    response = requests.post(
        url,
        json=payload,
        timeout=120,  # 真实 LLM 可能比较慢，所以这里给 120 秒
    )

    # 如果接口返回 4xx 或 5xx，这里会直接抛异常。
    # 这样我们可以知道是哪条样例出错。
    response.raise_for_status()

    return response.json()


def build_retrieve_payload(case: dict[str, Any]) -> dict[str, Any]:
    """
    构造 /api/retrieve 的请求体。

    注意：
    /api/retrieve 的字段叫 query。
    """
    payload = {
        "query": case["question"],
        "top_k": case.get("top_k", 5),
    }

    # 如果样例里有 product，就传 product。
    # 后续 Day8 做 Router 之后，才可以不手动传 product。
    if case.get("product") is not None:
        payload["product"] = case.get("product")

    if case.get("language") is not None:
        payload["language"] = case.get("language")

    return payload


def build_chat_payload(case: dict[str, Any]) -> dict[str, Any]:
    """
    构造 /api/chat 的请求体。

    注意：
    /api/chat 的字段叫 question。
    """
    payload = {
        "question": case["question"],
        "top_k": case.get("top_k", 5),
    }

    if case.get("product") is not None:
        payload["product"] = case.get("product")

    if case.get("language") is not None:
        payload["language"] = case.get("language")

    return payload


def main() -> None:
    """
    主流程：
    1. 检查测试样例文件是否存在；
    2. 读取测试样例；
    3. 逐条调用 /api/retrieve 和 /api/chat；
    4. 把结果写入 data/outputs/day7_eval_results.jsonl。
    """

    if not CASE_FILE.exists():
        raise FileNotFoundError(f"找不到测试样例文件：{CASE_FILE}")

    # 确保输出目录存在。
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    cases = read_jsonl(CASE_FILE)

    print(f"Loaded {len(cases)} test cases.")
    print(f"Input file: {CASE_FILE}")
    print(f"Output file: {OUTPUT_FILE}")
    print("-" * 60)

    with OUTPUT_FILE.open("w", encoding="utf-8") as out:
        for case in cases:
            case_id = case["id"]
            question = case["question"]

            print(f"Testing {case_id}: {question}")

            retrieve_payload = build_retrieve_payload(case)
            chat_payload = build_chat_payload(case)

            retrieve_result = None
            chat_result = None
            retrieve_error = None
            chat_error = None

            # 1. 请求 /api/retrieve
            try:
                retrieve_result = post_json("/api/retrieve", retrieve_payload)
            except Exception as e:
                retrieve_error = str(e)

            # 2. 请求 /api/chat
            try:
                chat_result = post_json("/api/chat", chat_payload)
            except Exception as e:
                chat_error = str(e)

            # 3. 保存当前样例的完整结果
            record = {
                "id": case_id,
                "case": case,
                "retrieve_payload": retrieve_payload,
                "chat_payload": chat_payload,
                "retrieve_result": retrieve_result,
                "chat_result": chat_result,
                "retrieve_error": retrieve_error,
                "chat_error": chat_error,
            }

            out.write(json.dumps(record, ensure_ascii=False) + "\n")

            if retrieve_error or chat_error:
                print(f"  Error: retrieve_error={retrieve_error}, chat_error={chat_error}")
            else:
                print("  OK")

    print("-" * 60)
    print(f"Done. Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()