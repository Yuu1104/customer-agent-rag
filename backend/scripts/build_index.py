from app.rag.vector_store import build_vector_store, query_vector_store


def main() -> None:
    print("[1/3] Building vector store from chunks.jsonl...")
    info = build_vector_store(batch_size=64)

    print("[2/3] Build finished.")
    print(info)

    print("[3/3] Running a quick retrieval test...")
    results = query_vector_store(
        query="空调遥控器怎么安装电池？",
        top_k=5,
        product="air_conditioner",
        language="zh",
    )

    for i, item in enumerate(results, start=1):
        metadata = item["metadata"]
        text = item["text"].replace("\n", " ")
        print("=" * 80)
        print(f"Rank: {i}")
        print(f"chunk_id: {item['chunk_id']}")
        print(f"distance: {item['distance']}")
        print(f"product: {metadata.get('product')}")
        print(f"manual_name: {metadata.get('manual_name')}")
        print(f"section_title: {metadata.get('section_title')}")
        print(f"text: {text[:300]}")


if __name__ == "__main__":
    main()
