"""
Sparse (BM25 keyword) retrieval via Pinecone + pinecone-text.
BM25Encoder converts text to sparse vectors compatible with Pinecone's
sparse_values format: {"indices": [...], "values": [...]}.
"""
from __future__ import annotations
from pinecone_text.sparse import BM25Encoder

_bm25: BM25Encoder | None = None


def get_bm25_encoder() -> BM25Encoder:
    global _bm25
    if _bm25 is None:
        _bm25 = BM25Encoder()
    return _bm25


def sparse_search(
    query: str,
    top_k: int = 20,
    namespace: str = "default",
    filter: dict | None = None,
) -> list[dict]:
    """Pure sparse (BM25 keyword) vector search."""
    from rag.retrieval.dense import get_pinecone_index

    bm25        = get_bm25_encoder()
    sparse_vec  = bm25.encode_queries(query)

    index = get_pinecone_index()
    resp  = index.query(
        sparse_vector=sparse_vec,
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
