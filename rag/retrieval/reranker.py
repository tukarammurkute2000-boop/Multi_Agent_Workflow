"""
Cross-encoder re-ranking (Stage 2 precision pass).

Stage 1 — fast retrieval (hybrid): returns top-30 candidates cheaply.
Stage 2 — re-ranker:  scores each (query, chunk) pair with a cross-encoder.
          Cross-encoders attend to the full pair jointly → much more accurate
          than bi-encoder cosine similarity.

Model: cross-encoder/ms-marco-MiniLM-L-6-v2
  — fast, 6-layer MiniLM, trained on MS MARCO passage ranking
  — outputs a relevance score (higher = more relevant)
"""
from __future__ import annotations
from sentence_transformers import CrossEncoder

_RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
_reranker: CrossEncoder | None = None


def get_reranker() -> CrossEncoder:
    global _reranker
    if _reranker is None:
        _reranker = CrossEncoder(_RERANK_MODEL)
    return _reranker


def rerank(
    query: str,
    candidates: list[dict],
    top_k: int = 5,
) -> list[dict]:
    """
    Re-rank candidates with cross-encoder and return top_k.

    Args:
        query:      original query (not the optimised search query)
        candidates: list of dicts with "text" key (from hybrid_search / dense_search)
        top_k:      number to return after re-ranking
    """
    if not candidates:
        return []
    top_k = min(top_k, len(candidates))

    reranker = get_reranker()
    pairs    = [(query, c["text"]) for c in candidates]
    scores   = reranker.predict(pairs)           # returns np.ndarray

    ranked = sorted(
        zip(candidates, scores.tolist()),
        key=lambda x: x[1],
        reverse=True,
    )
    return [
        {**cand, "rerank_score": round(score, 4)}
        for cand, score in ranked[:top_k]
    ]
