"""
AI Discovery sub-agent — Phase 2, Scouting.
RAG technique: CRAG (Corrective RAG) + Hybrid Retrieval + Re-ranking.

Why CRAG here:
  Matching startups against a fund thesis is a precision task.
  If the initial retrieval returns irrelevant thesis docs, CRAG automatically
  reformulates the query and tries again before scoring — preventing the LLM
  from making decisions on bad context.
"""
from state.schema import VenturePilotState
from rag.retrieval.crag import corrective_rag
from rag.retrieval.guardrails import check_input


async def run_ai_discovery(state: VenturePilotState) -> VenturePilotState:
    """Match scraped startups against fund thesis using CRAG."""
    startups    = state.get("startups", [])
    fund_config = state.get("fund_config", {})
    thesis      = fund_config.get("thesis", {})

    if not startups:
        return state

    # Build a search query from the fund thesis
    sectors    = ", ".join(fund_config.get("sectors", [])) or "technology"
    stages     = ", ".join(fund_config.get("stages",  [])) or "early-stage"
    thesis_str = str(thesis) if thesis else f"{stages} {sectors} startup"
    query      = f"startup matching fund thesis: {thesis_str}"

    guard = check_input(query)
    if not guard["safe"]:
        return state

    # CRAG: hybrid retrieval → relevance judge → optional reformulation → rerank
    rag_result = await corrective_rag(
        query=query,
        namespace="startup_profiles",
        top_k=10,
        relevance_threshold=0.45,
        max_reformulations=2,
    )

    context    = rag_result.get("results", [])
    confidence = rag_result.get("confidence", 0.0)

    # Attach RAG context to each startup for downstream scoring
    matched = []
    for startup in startups:
        matched.append({
            **startup,
            "rag_thesis_context": [c["text"] for c in context[:3]],
            "rag_confidence":     confidence,
            "query_used":         rag_result.get("query_used", query),
        })

    state["startups"] = matched
    return state
