from pathlib import Path
from typing import Any

import pandas as pd


def read_csv_with_fallback(csv_path: str | Path) -> pd.DataFrame:
    """
    读取 CSV 文件，自动尝试常见中文编码。

    为什么需要这个函数：
    1. CSV 文件可能是 utf-8、utf-8-sig、gbk 等不同编码；
    2. 如果编码不匹配，中文可能乱码或直接报错；
    3. 统一封装后，其他模块不用关心编码细节。
    """
    path = Path(csv_path)

    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    encodings = ["utf-8", "utf-8-sig", "gbk", "gb18030"]
    last_error: Exception | None = None

    for encoding in encodings:
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError as e:
            last_error = e

    raise UnicodeDecodeError(
        "unknown",
        b"",
        0,
        1,
        f"Failed to decode {path} with encodings {encodings}. Last error: {last_error}",
    )


def read_text_with_fallback(file_path: str | Path) -> str:
    """
    读取 txt 文件，自动尝试常见中文编码。
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Text file not found: {path}")

    encodings = ["utf-8", "utf-8-sig", "gbk", "gb18030"]
    last_error: Exception | None = None

    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError as e:
            last_error = e

    raise UnicodeDecodeError(
        "unknown",
        b"",
        0,
        1,
        f"Failed to decode {path} with encodings {encodings}. Last error: {last_error}",
    )


def load_questions(csv_path: str | Path) -> list[dict[str, Any]]:
    """
    读取 question_public.csv，返回问题列表。

    返回格式：
    [
        {"id": 1, "question": "请问..."},
        {"id": 2, "question": "如何..."}
    ]
    """
    df = read_csv_with_fallback(csv_path)

    required_cols = {"id", "question"}
    missing_cols = required_cols - set(df.columns)

    if missing_cols:
        raise ValueError(f"Missing columns in questions CSV: {missing_cols}")

    records = []

    for _, row in df.iterrows():
        records.append(
            {
                "id": int(row["id"]),
                "question": str(row["question"]),
            }
        )

    return records


def load_submission_example(csv_path: str | Path) -> list[dict[str, Any]]:
    """
    读取 submission_example.csv，确认提交格式。

    submission_example.csv 通常包含：
    id, ret
    """
    df = read_csv_with_fallback(csv_path)

    required_cols = {"id", "ret"}
    missing_cols = required_cols - set(df.columns)

    if missing_cols:
        raise ValueError(f"Missing columns in submission example CSV: {missing_cols}")

    return df.to_dict(orient="records")


def load_manual_txt_files(manual_root: str | Path) -> list[dict[str, str]]:
    """
    递归读取知识库中的所有 txt 手册文件。

    返回格式：
    [
        {
            "file_name": "空调手册.txt",
            "file_path": ".../空调手册.txt",
            "text": "手册正文..."
        }
    ]
    """
    root = Path(manual_root)

    if not root.exists():
        raise FileNotFoundError(f"Manual root not found: {root}")

    txt_files = sorted(root.rglob("*.txt"))

    manuals = []

    for file_path in txt_files:
        text = read_text_with_fallback(file_path)

        manuals.append(
            {
                "file_name": file_path.name,
                "file_path": str(file_path),
                "text": text,
            }
        )

    return manuals