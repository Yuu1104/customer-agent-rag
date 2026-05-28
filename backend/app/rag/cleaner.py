import ast
import re
from typing import Any

def clean_question(text: str) -> str:
    """
    清洗用户问题文本。

    处理目标：
    1. 去掉首尾空白；
    2. 统一换行符；
    3. 去掉 CSV 中残留的多余引号；
    4. 去掉每行末尾多余逗号；
    5. 保留多问题之间的换行。
    """
    if text is None:
        return ""

    cleaned = str(text)

    # 统一换行符
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")

    # 去掉首尾空白
    cleaned = cleaned.strip()

    # 按行处理，因为你的问题中可能一行是一个子问题
    lines = cleaned.split("\n")
    new_lines = []

    for line in lines:
        line = line.strip()

        # 去掉行尾逗号，例如："xxx",
        if line.endswith(","):
            line = line[:-1].strip()

        # 去掉包裹整行的中英文引号
        line = line.strip('"').strip("'").strip("“").strip("”")

        # 压缩行内多个空格
        line = re.sub(r"[ \t]+", " ", line)

        if line:
            new_lines.append(line)

    # 用换行连接，保留多问题结构
    cleaned = "\n".join(new_lines)

    # 连续多个空行压缩
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

    return cleaned.strip()


def clean_manual_text(text: str) -> str:
    """
    清洗手册文本。

    注意：
    1. 保留 <PIC> 标记，后续要用于图文关联；
    2. 不做过度清洗，避免破坏手册结构；
    3. 处理原始 txt 中可能存在的 ["..."] 外层包装；
    4. 将文本中的 \\n 还原为真正换行。
    """
    if text is None:
        return ""

    cleaned = str(text).strip()

    # 情况一：原始文本是类似 ["xxx\\nxxx"] 的 Python 列表字符串
    # 尝试用 ast.literal_eval 安全解析
    if cleaned.startswith("[") and cleaned.endswith("]"):
        try:
            parsed = ast.literal_eval(cleaned)

            if isinstance(parsed, list):
                cleaned = "\n".join(str(item) for item in parsed)
            else:
                cleaned = str(parsed)

        except (SyntaxError, ValueError):
            # 如果解析失败，再走保守处理
            if cleaned.startswith('["') and cleaned.endswith('"]'):
                cleaned = cleaned[2:-2].strip()
            elif cleaned.startswith("['") and cleaned.endswith("']"):
                cleaned = cleaned[2:-2].strip()
            else:
                cleaned = cleaned[1:-1].strip()

    # 统一换行符
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")

    # 将字面量 \\n 还原为真正换行
    cleaned = cleaned.replace("\\n", "\n")

    # 去掉 BOM 等不可见字符
    cleaned = cleaned.replace("\ufeff", "")

    # 再去掉可能残留的首尾引号
    cleaned = cleaned.strip().strip('"').strip("'")

    # 统一 <PIC> 标记，不删除
    cleaned = re.sub(r"\s*<\s*PIC\s*>\s*", " <PIC> ", cleaned, flags=re.IGNORECASE)

    # 压缩多余空格，但保留换行结构
    cleaned = re.sub(r"[ \t]+", " ", cleaned)

    # 压缩连续空行
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

    return cleaned.strip()


def clean_questions(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    批量清洗问题记录。
    """
    cleaned_records = []

    for item in records:
        cleaned_records.append(
            {
                "id": item["id"],
                "question": clean_question(item["question"]),
            }
        )

    return cleaned_records


def clean_manuals(records: list[dict[str, str]]) -> list[dict[str, str]]:
    """
    批量清洗手册记录。
    """
    cleaned_records = []

    for item in records:
        cleaned_records.append(
            {
                "file_name": item["file_name"],
                "file_path": item["file_path"],
                "text": clean_manual_text(item["text"]),
            }
        )

    return cleaned_records