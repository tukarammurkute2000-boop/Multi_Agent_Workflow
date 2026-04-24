"""
Autonomous RAG — the system decides whether to retrieve at all.

Unlike Adaptive RAG (which adapts depth), Autonomous RAG asks:
  "Does this question even need external documents?"

If yes  → generate an optimised search query and retrieve.
If no   → signal LLM to answer from its parametric knowledge directly.

Used in: Reporting Agent (reports have sections that need data and sections
         that can be generated from general knowledge — no point retrieving for
         standard boilerplate sections).
"""
from __future__ import annotations
from rag.retrieval.hybrid import hybrid_search
from rag.retrieval.reranker import rerank
from rag.retrieval.guardrails import check_input
from rag.judge.llm_judge import decide_retrieval


async def autonomous_retrieve(
    query: str,
    namespace: str = "default",
    top_k: int = 5,
) -> dict:
    """
    Autonomous RAG entry point.

    Returns:
        {
            "needs_retrieval": bool,
            "context":         list[dict],   # empty if no retrieval needed
            "optimized_query": str,          # the query actually sent to Pinecone
            "reason":          str,          # LLM's reasoning
        }
    """
    # ── Input guardrail ───────────────────────────────────────────────────────
    guard = check_input(query)
    if not guard["safe"]:
        return {"needs_retrieval": False, "context": [], "optimized_query": query,
                "reason": guard["reason"]}

    # ── LLM decides whether retrieval is needed ───────────────────────────────
    decision = await decide_retrieval(query)
    needs_retrieval = decision.get("needs_retrieval", True)
    optimized_query = decision.get("optimized_query", query) or query
    reason          = decision.get("reason", "")

    if not needs_retrieval:
        return {"needs_retrieval": False, "context": [], "optimized_query": query, "reason": reason}

    # ── Retrieve with optimised query ─────────────────────────────────────────
    candidates = hybrid_search(optimized_query, top_k=20, namespace=namespace)
    reranked   = rerank(query, candidates, top_k=top_k)   # rerank against original query

    return {
        "needs_retrieval": True,
        "context":         reranked,
        "optimized_query": optimized_query,
        "reason":          reason,
    }
