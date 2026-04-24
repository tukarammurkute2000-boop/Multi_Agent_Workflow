"""
Dense vector retrieval via Pinecone.
Index is created on first call if it doesn't already exist.
Dimension: 384 (all-MiniLM-L6-v2)
Metric: dotproduct (required for Pinecone hybrid search)
"""
from __future__ import annotations
from config.settings import PINECONE_API_KEY, PINECONE_INDEX_NAME, PINECONE_ENVIRONMENT

_index = None
_DIMENSION = 384


def get_pinecone_index():
    global _index
    if _index is not None:
        return _index

    from pinecone import Pinecone, ServerlessSpec
    pc = Pinecone(api_key=PINECONE_API_KEY)

    existing = [idx.name for idx in pc.list_indexes()]
    if PINECONE_INDEX_NAME not in existing:
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=_DIMENSION,
            metric="dotproduct",          # required for hybrid (dense + sparse) in Pinecone
            spec=ServerlessSpec(
                cloud="aws",
                region=PINECONE_ENVIRONMENT or "us-east-1",
            ),
        )

    _index = pc.Index(PINECONE_INDEX_NAME)
    return _index


def dense_search(
    query_vector: list[float],
    top_k: int = 20,
    namespace: str = "default",
    filter: dict | None = None,
) -> list[dict]:
    """Pure dense (semantic) vector search."""
    index = get_pinecone_index()
    resp  = index.query(
        vector=query_vector,
        top_k=top_k,
        include_metadata=True,
        namespace=namespace,
        filter=filter,
    )
    return [
        {
            "id":       m.id,
            "score":    m.score,
            "text":     m.metadata.get("text", ""),
            "metadata": m.metadata,
        }
        for m in resp.matches
    ]
