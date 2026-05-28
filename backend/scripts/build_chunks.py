import json
from pathlib import Path
from typing import Any
 
from app.rag.splitter import split_manual_to_chunks
 
 
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
 
MANUALS_CLEAN_PATH = DATA_PROCESSED_DIR / "manuals_clean.jsonl"
CHUNKS_PATH = DATA_PROCESSED_DIR / "chunks.jsonl"
CHUNKS_OVERVIEW_PATH = DATA_PROCESSED_DIR / "chunks_overview.json"
 
 
def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records
 
 
def save_jsonl(records: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
 
 
def save_json(data: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
 
 
def main() -> None:
    print("[1/4] Loading manuals_clean.jsonl...")
    manuals = read_jsonl(MANUALS_CLEAN_PATH)
 
    print("[2/4] Splitting manuals into chunks...")
    all_chunks = []
    for manual in manuals:
        chunks = split_manual_to_chunks(manual)
        all_chunks.extend(chunks)
 
    print("[3/4] Saving chunks.jsonl...")
    save_jsonl(all_chunks, CHUNKS_PATH)
 
    lengths = [chunk["char_count"] for chunk in all_chunks]
    product_counts = {}
    for chunk in all_chunks:
        product = chunk["product"]
        product_counts[product] = product_counts.get(product, 0) + 1
 
    overview = {
        "manual_count": len(manuals),
        "chunk_count": len(all_chunks),
        "avg_chunk_chars": round(sum(lengths) / len(lengths), 2) if lengths else 0,
        "min_chunk_chars": min(lengths) if lengths else 0,
        "max_chunk_chars": max(lengths) if lengths else 0,
        "product_counts": product_counts,
        "pic_chunk_count": sum(1 for chunk in all_chunks if chunk["has_pic"]),
        "sample_chunks": all_chunks[:5],
    }
 
    save_json(overview, CHUNKS_OVERVIEW_PATH)
 
    print("[4/4] Done.")
    print(f"Manuals: {len(manuals)}")
    print(f"Chunks: {len(all_chunks)}")
    print(f"Saved: {CHUNKS_PATH}")
    print(f"Saved: {CHUNKS_OVERVIEW_PATH}")
 
 
if __name__ == "__main__":
    main()
