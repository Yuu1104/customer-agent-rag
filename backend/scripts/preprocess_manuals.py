import json
from pathlib import Path
from typing import Any

from app.rag.cleaner import clean_manuals, clean_questions
from app.rag.loader import load_manual_txt_files, load_questions, load_submission_example


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

QUESTION_PATH = DATA_RAW_DIR / "question_public.csv"
SUBMISSION_EXAMPLE_PATH = DATA_RAW_DIR / "submission_example.csv"
KNOWLEDGE_BASE_DIR = DATA_RAW_DIR / "KownledgeBase"

QUESTIONS_CLEAN_PATH = DATA_PROCESSED_DIR / "questions_clean.jsonl"
MANUALS_CLEAN_PATH = DATA_PROCESSED_DIR / "manuals_clean.jsonl"
DATA_OVERVIEW_PATH = DATA_PROCESSED_DIR / "data_overview.json"


def save_jsonl(records: list[dict[str, Any]], output_path: Path) -> None:
    """
    保存 JSONL 文件。
    JSONL 是一行一个 JSON 对象，适合保存大量文本记录。
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def save_json(data: dict[str, Any], output_path: Path) -> None:
    """
    保存普通 JSON 文件。
    这里用于保存数据统计信息。
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main() -> None:
    print("[1/5] Loading questions...")
    questions = load_questions(QUESTION_PATH)
    questions_clean = clean_questions(questions)

    print("[2/5] Loading submission example...")
    submission_example = load_submission_example(SUBMISSION_EXAMPLE_PATH)

    print("[3/5] Loading manual txt files...")
    manuals = load_manual_txt_files(KNOWLEDGE_BASE_DIR)
    manuals_clean = clean_manuals(manuals)

    print("[4/5] Saving processed files...")
    save_jsonl(questions_clean, QUESTIONS_CLEAN_PATH)
    save_jsonl(manuals_clean, MANUALS_CLEAN_PATH)

    overview = {
        "question_count": len(questions_clean),
        "submission_example_count": len(submission_example),
        "manual_txt_count": len(manuals_clean),
        "question_sample": questions_clean[:3],
        "manual_sample": [
            {
                "file_name": item["file_name"],
                "file_path": item["file_path"],
                "text_preview": item["text"][:200],
                "text_length": len(item["text"]),
            }
            for item in manuals_clean[:3]
        ],
    }

    save_json(overview, DATA_OVERVIEW_PATH)

    print("[5/5] Done.")
    print(f"Questions: {len(questions_clean)}")
    print(f"Submission examples: {len(submission_example)}")
    print(f"Manual txt files: {len(manuals_clean)}")
    print(f"Saved: {QUESTIONS_CLEAN_PATH}")
    print(f"Saved: {MANUALS_CLEAN_PATH}")
    print(f"Saved: {DATA_OVERVIEW_PATH}")


if __name__ == "__main__":
    main()