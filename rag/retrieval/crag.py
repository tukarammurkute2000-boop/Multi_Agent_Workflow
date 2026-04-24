"""
CRAG — Corrective Retrieval-Augmented Generation.

Flow:
  1. Retrieve with hybrid search
  2. Judge evaluates retrieval quality (score 0-1)
  3. If quality >= threshold → accept and re-rank
  4. If quality < threshold  → reformulate query, try again (max_reformulations times)
  5. Always re-rank final candidates before returning

This prevents silently returning irrelevant chunks to the LLM.
"""
from __future__ import annotations
from rag.retrieval.hybrid import hybrid_search
from rag.retrieval.reranker import rerank
from rag.judge.llm_judge import evaluate_relevance


async def corrective_rag(
    query: str,
    namespace: str = "default",
    top_k: int = 5,
    relevance_threshold: float = 0.5,
    max_reformulations: int = 2,
) -> dict:
    """
    CRAG pipeline with automatic query correction.

    Returns:
        {
            "results":          list[dict],   # re-ranked chunks
            "confidence":       float,        # final relevance score
            "query_used":       str,          # possibly reformulated query
            "reformulations":   int,          # how many times query was corrected
        }
    """
    current_query  = query
    reformulations = 0
    best_results   = []
    confidence     = 0.0

    while reformulations <= max_reformulations:
        # ── Step 1: Hybrid retrieval ─────────────────────────────────────────
        candidates = hybrid_search(current_query, top_k=20, namespace=namespace)

        if not candidates:
            break

        # ── Step 2: Judge relevance ──────────────────────────────────────────
        top_texts  = [c["text"] for c in candidates[:5]]
        evaluation = await evaluate_relevance(current_query, top_texts)
        confidence = evaluation.get("score", 0.0)

        # ── Step 3: Accept if good enough ────────────────────────────────────
        if confidence >= relevance_threshold:
            best_results = candidates
            break

        # ── Step 4: Reformulate and retry ────────────────────────────────────
        reformulated = evaluation.get("reformulated_query", "").strip()
        if not reformulated or reformulations >= max_reformulations:
            best_results = candidates   # use best available
            break

        current_query  = reformulated
        reformulations += 1

    # ── Step 5: Re-rank final candidates ─────────────────────────────────────
    reranked = rerank(query, best_results, top_k=top_k)

    return {
        "results":        reranked,
        "confidence":     confidence,
        "query_used":     current_query,
        "reformulations": reformulations,
    }
