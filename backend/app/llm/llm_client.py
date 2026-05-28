import os
from typing import Any

from dotenv import load_dotenv


# 读取 .env 文件中的环境变量。
# 例如 USE_MOCK_LLM、LLM_API_KEY、LLM_BASE_URL、LLM_MODEL。
load_dotenv()


def _is_enabled(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def generate_answer(messages: list[dict[str, str]]) -> str:
    """调用 LLM 生成回答。

    参数 messages 是 Chat Completions 常见的消息格式：
    [
        {"role": "system", "content": "系统角色设定"},
        {"role": "user", "content": "用户问题和上下文"}
    ]

    返回值是模型生成的 answer 字符串。
    """

    # 第一步：先看是否启用 Mock 模式。
    # Mock 模式不真正调用大模型，只返回一个模拟答案。
    # 初学阶段建议先用 Mock 模式验证接口流程。
    use_mock = _is_enabled(os.getenv("USE_MOCK_LLM"))
    if use_mock:
        return (
            "【Mock 回答】我已经根据检索到的手册证据生成回答。"
            "如果这是中文空调遥控器电池问题，回答应包含：取下电池盖、"
            "按正负极装入电池、重新装上电池盖。"
        )

    # 第二步：读取真实 LLM 配置。
    api_key = os.getenv("LLM_API_KEY") or os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("LLM_BASE_URL") or os.getenv("DEEPSEEK_BASE_URL")
    model = os.getenv("LLM_MODEL") or os.getenv("DEEPSEEK_MODEL")

    # 如果没有配置 API Key 或模型名，直接报错。
    # 这样可以让问题暴露得更清楚，而不是让程序静默失败。
    if not api_key:
        raise RuntimeError(
            "缺少 LLM_API_KEY 或 DEEPSEEK_API_KEY，请在 backend/.env 中配置，或设置 USE_MOCK_LLM=true"
        )
    if not model:
        raise RuntimeError(
            "缺少 LLM_MODEL 或 DEEPSEEK_MODEL，请在 backend/.env 中配置，或设置 USE_MOCK_LLM=true"
        )

    # 第三步：创建 OpenAI-compatible 客户端。
    # 如果使用 OpenAI 官方接口，可以不配置 base_url。
    # 如果使用 DeepSeek、Qwen 等兼容接口，通常需要配置 base_url。
    try:
        from openai import OpenAI
    except ModuleNotFoundError as exc:
        raise RuntimeError("缺少 openai 依赖，请先运行 pip install -r backend/requirements.txt") from exc

    client_kwargs: dict[str, Any] = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url

    client = OpenAI(**client_kwargs)

    # 第四步：调用模型生成回答。
    completion = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,  # 温度越低，回答越稳定。客服问答不宜太发散。
    )

    # 第五步：取出模型返回的文本。
    answer = completion.choices[0].message.content
    return answer or ""
