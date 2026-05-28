import json
from pathlib import Path
from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
VECTOR_DB_DIR = DATA_DIR / "vector_db" / "chroma"

CHUNKS_PATH = PROCESSED_DIR / "chunks.jsonl"
COLLECTION_NAME = "manual_chunks"
EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def get_chroma_client() -> chromadb.PersistentClient:
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(VECTOR_DB_DIR))


def get_or_create_collection(client: chromadb.PersistentClient):
    return client.get_or_create_collection(name=COLLECTION_NAME)


def build_embedding_text(chunk: dict[str, Any]) -> str:
    section_path = chunk.get("section_path") or []
    if isinstance(section_path, list):
        section_path_text = " / ".join(section_path)
    else:
        section_path_text = str(section_path)

    parts = [
        chunk.get("manual_name", ""),
        section_path_text,
        chunk.get("section_title", ""),
        chunk.get("text", ""),
    ]
    return "\n".join([p for p in parts if p]).strip()


def build_metadata(chunk: dict[str, Any]) -> dict[str, Any]:
    section_path = chunk.get("section_path") or []
    if isinstance(section_path, list):
        section_path_str = " / ".join(section_path)
    else:
        section_path_str = str(section_path)

    return {
        "chunk_id": chunk.get("chunk_id", ""),
        "product": chunk.get("product", "unknown"),
        "manual_name": chunk.get("manual_name", ""),
        "manual_title": chunk.get("manual_title", ""),
        "language": chunk.get("language", ""),
        "section_title": chunk.get("section_title", ""),
        "section_path": section_path_str,
        "source_file": chunk.get("source_file", ""),
        "file_path": chunk.get("file_path", ""),
        "chunk_index": int(chunk.get("chunk_index", 0)),
        "char_count": int(chunk.get("char_count", 0)),
        "has_pic": bool(chunk.get("has_pic", False)),
        "image_paths": json.dumps(chunk.get("image_paths", []), ensure_ascii=False),
    }


def reset_collection(client: chromadb.PersistentClient) -> None:
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass


def build_vector_store(batch_size: int = 64) -> dict[str, Any]:
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(f"chunks.jsonl not found: {CHUNKS_PATH}")

    chunks = read_jsonl(CHUNKS_PATH)
    model = get_embedding_model()
    client = get_chroma_client()

    reset_collection(client)
    collection = get_or_create_collection(client)

    total = len(chunks)
    added = 0

    for start in range(0, total, batch_size):
        batch = chunks[start:start + batch_size]

        ids = [chunk["chunk_id"] for chunk in batch]
        documents = [chunk["text"] for chunk in batch]
        embedding_texts = [build_embedding_text(chunk) for chunk in batch]
        metadatas = [build_metadata(chunk) for chunk in batch]

        embeddings = model.encode(
            embedding_texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
        ).tolist()

        collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )

        added += len(batch)
        print(f"Added {added}/{total} chunks")

    return {
        "chunk_count": total,
        "collection_name": COLLECTION_NAME,
        "vector_db_dir": str(VECTOR_DB_DIR),
        "embedding_model": EMBEDDING_MODEL_NAME,
    }


def load_vector_store():
    client = get_chroma_client()
    return get_or_create_collection(client)


def build_where_filter(
    product: str | None = None,
    language: str | None = None,
) -> dict[str, Any] | None:
    conditions: list[dict[str, Any]] = []

    if product:
        conditions.append({"product": product})

    if language:
        conditions.append({"language": language})

    if not conditions:
        return None

    if len(conditions) == 1:
        return conditions[0]

    return {"$and": conditions}


def query_vector_store(
    query: str,
    top_k: int = 5,
    product: str | None = None,
    language: str | None = None,
) -> list[dict[str, Any]]:
    model = get_embedding_model()
    collection = load_vector_store()

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True,
        show_progress_bar=False,
    ).tolist()

    query_kwargs: dict[str, Any] = {
        "query_embeddings": query_embedding,
        "n_results": top_k,
        "include": ["documents", "metadatas", "distances"],
    }

    where_filter = build_where_filter(product=product, language=language)
    if where_filter:
        query_kwargs["where"] = where_filter

    results = collection.query(**query_kwargs)

    output: list[dict[str, Any]] = []
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for chunk_id, document, metadata, distance in zip(ids, documents, metadatas, distances):
        output.append({
            "chunk_id": chunk_id,
            "text": document,
            "metadata": metadata,
            "distance": distance,
        })

    return output
