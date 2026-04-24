"""
Adaptive RAG pipeline.

Adapts retrieval depth to query complexity:
  SIMPLE    → skip retrieval, answer from LLM parametric memory
  SINGLE    → one hybrid-search + rerank pass
  MULTI_HOP → LLM decomposes query → parallel sub-queries → merged + reranked

Used in: Pipeline Agent, Portfolio Agent, Investor Agent
(agents that receive complex, multi-faceted questions)
"""
from __future__ import annotations
from rag.adaptive.router import classify_query, QueryComplexity
from rag.retrieval.hybrid import hybrid_search
from rag.retrieval.reranker import rerank
from rag.retrieval.guardrails import check_input
from rag.judge.llm_judge import decompose_query


async def adaptive_retrieve(
    query: str,
    namespace: str = "default",
    top_k: int = 5,
) -> dict:
    """
    Adaptive RAG entry point.

    Returns:
        {
            "context":     list[dict],   # retrieved + re-ranked chunks
            "strategy":    str,          # "simple" | "single_hop" | "multi_hop" | "blocked"
            "sub_queries": list[str],    # sub-queries used (len=1 for single, len>1 for multi-hop)
        }
    """
    # ── Input guardrail ───────────────────────────────────────────────────────
    guard = check_input(query)
    if not guard["safe"]:
        return {"context": [], "strategy": "blocked", "reason": guard["reason"], "sub_queries": []}

    complexity = classify_query(query)

    # ── SIMPLE: no retrieval ──────────────────────────────────────────────────
    if complexity == QueryComplexity.SIMPLE:
        return {"context": [], "strategy": "simple", "sub_queries": [query]}

    # ── SINGLE HOP: one round ─────────────────────────────────────────────────
    if complexity == QueryComplexity.SINGLE:
        candidates = hybrid_search(query, top_k=20, namespace=namespace)
        reranked   = rerank(query, candidates, top_k=top_k)
        return {"context": reranked, "strategy": "single_hop", "sub_queries": [query]}

    # ── MULTI HOP: decompose → retrieve per sub-query → merge → rerank ────────
    sub_queries = await decompose_query(query)
    seen: dict[str, dict] = {}

    for sq in sub_queries:
        hits = hybrid_search(sq, top_k=10, namespace=namespace)
        for h in hits:
            seen[h["id"]] = h           # deduplicate by Pinecone chunk ID

    all_candidates = list(seen.values())
    reranked       = rerank(query, all_candidates, top_k=top_k)

    return {"context": reranked, "strategy": "multi_hop", "sub_queries": sub_queries}
