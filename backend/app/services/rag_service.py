from app.rag.vector_store import query_vector_store
from app.schemas.retrieve_schema import RetrieveResponse, RetrieveResult


def retrieve_only(
    query: str,
    product: str | None = None,
    language: str | None = None,
    top_k: int = 5,
) -> RetrieveResponse:
    items = query_vector_store(
        query=query,
        top_k=top_k,
        product=product,
        language=language,
    )

    results: list[RetrieveResult] = []
    for item in items:
        results.append(
            RetrieveResult(
                chunk_id=item["chunk_id"],
                text=item["text"],
                metadata=item["metadata"],
                distance=float(item["distance"]),
            )
        )

    return RetrieveResponse(
        query=query,
        product=product,
        language=language,
        top_k=top_k,
        results=results,
    )