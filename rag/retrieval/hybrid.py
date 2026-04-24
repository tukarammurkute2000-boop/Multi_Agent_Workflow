"""
Hybrid retrieval = dense (semantic) + sparse (BM25 keyword) fused via RRF.

Why hybrid:
  - Dense catches conceptual/semantic matches ("early stage B2B")
  - Sparse catches exact terms ("FinStack", "Series A", specific names)
  - RRF fusion is rank-based → no score normalisation needed between the two systems
"""
from __future__ import annotations
from rag.embeddings.encoder import encode_query
from rag.retrieval.dense import dense_search
from rag.retrieval.sparse import sparse_search


def reciprocal_rank_fusion(
    dense_results:  list[dict],
    sparse_results: list[dict],
    k: int = 60,
) -> list[dict]:
    """
    Combine dense and sparse ranked lists using Reciprocal Rank Fusion.
    RRF score = Σ 1/(k + rank)  where k=60 is standard.
    """
    rrf_scores: dict[str, float] = {}
    texts:      dict[str, str]   = {}
    metas:      dict[str, dict]  = {}

    for rank, hit in enumerate(dense_results):
        cid = hit["id"]
        rrf_scores[cid] = rrf_scores.get(cid, 0.0) + 1.0 / (k + rank + 1)
        texts[cid] = hit["text"]
        metas[cid] = hit["metadata"]

    for rank, hit in enumerate(sparse_results):
        cid = hit["id"]
        rrf_scores[cid] = rrf_scores.get(cid, 0.0) + 1.0 / (k + rank + 1)
        if cid not in texts:
            texts[cid] = hit["text"]
            metas[cid] = hit["metadata"]

    sorted_ids = sorted(rrf_scores, key=lambda x: rrf_scores[x], reverse=True)
    return [
        {"id": cid, "score": rrf_scores[cid], "text": texts[cid], "metadata": metas[cid]}
        for cid in sorted_ids
    ]


def hybrid_search(
    query: str,
    top_k: int = 10,
    namespace: str = "default",
    filter: dict | None = None,
    fetch_k: int = 30,
) -> list[dict]:
    """
    Full hybrid search pipeline:
      1. Encode query with all-MiniLM-L6-v2
      2. Dense retrieval   → top fetch_k results
      3. Sparse retrieval  → top fetch_k results
      4. RRF fusion        → merged ranked list
      5. Return top_k
    """
    query_vec = encode_query(query)

    dense  = dense_search(query_vec, top_k=fetch_k, namespace=namespace, filter=filter)
    sparse = sparse_search(query,    top_k=fetch_k, namespace=namespace, filter=filter)

    fused = reciprocal_rank_fusion(dense, sparse)
    return fused[:top_k]
