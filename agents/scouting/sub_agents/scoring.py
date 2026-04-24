"""
Scoring sub-agent — Phase 2, Scouting.
RAG technique: Hybrid Retrieval + Re-ranking.

Retrieves comparable past deals and scoring rubrics from Pinecone
to give the LLM grounding when scoring new startups.
"""
from state.schema import VenturePilotState
from rag.retrieval.hybrid import hybrid_search
from rag.retrieval.reranker import rerank


async def run_scoring(state: VenturePilotState) -> VenturePilotState:
    """Score each startup against fund criteria using RAG-grounded LLM scoring."""
    startups    = state.get("startups", [])
    fund_config = state.get("fund_config", {})

    if not startups:
        return state

    scored = []
    for startup in startups:
        name    = startup.get("name", "unknown startup")
        sector  = startup.get("sector", "technology")
        stage   = startup.get("stage",  "early-stage")
        query   = f"scoring rubric and comparable deals for {stage} {sector} startup like {name}"

        # Hybrid search: catch both "SaaS scoring" (semantic) and exact rubric names (keyword)
        candidates = hybrid_search(query, top_k=20, namespace="fund_data")

        # Re-rank: cross-encoder picks the most scoring-relevant chunks
        context    = rerank(query, candidates, top_k=5)
        ctx_texts  = [c["text"] for c in context]

        scored.append({
            **startup,
            "score":             None,     # LLM call to be implemented
            "scoring_context":   ctx_texts,
            "scoring_query":     query,
        })

    state["scored_startups"] = scored
    return state
