"""
Business Diligence sub-agent — Phase 2, Scouting.
RAG technique: Hybrid Retrieval + Re-ranking.

Retrieves market sizing data, competitor landscapes, and business model
benchmarks from the knowledge base.
"""
from state.schema import VenturePilotState
from rag.retrieval.hybrid import hybrid_search
from rag.retrieval.reranker import rerank


async def run_business_diligence(state: VenturePilotState) -> VenturePilotState:
    """GenAI generates and evaluates business diligence questions with RAG context."""
    scored_startups = state.get("scored_startups", [])

    if not scored_startups:
        return state

    updated = []
    for startup in scored_startups:
        name    = startup.get("name", "startup")
        sector  = startup.get("sector", "technology")
        query   = (
            f"business model, market size, competitive landscape "
            f"due diligence for {sector} startup {name}"
        )

        candidates = hybrid_search(query, top_k=20, namespace="market_reports")
        context    = rerank(query, candidates, top_k=5)

        updated.append({
            **startup,
            "business_diligence_context": [c["text"] for c in context],
            "business_diligence_done":    True,
        })

    state["scored_startups"] = updated
    return state
