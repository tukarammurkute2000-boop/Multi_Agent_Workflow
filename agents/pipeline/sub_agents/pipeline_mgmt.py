"""
Pipeline Management sub-agent — Phase 3, Pipeline.
RAG technique: Adaptive RAG.

Why Adaptive RAG here:
  Pipeline queries range from simple ("list all startups in diligence")
  to complex multi-hop ("which startups have tech issues AND are raising
  in FinTech AND have a mentor assigned this quarter?").
  Adaptive RAG handles both efficiently.
"""
from state.schema import VenturePilotState
from rag.adaptive.pipeline import adaptive_retrieve


async def run_pipeline_mgmt(state: VenturePilotState) -> VenturePilotState:
    """
    Load and update pipeline state with Adaptive RAG context.
    Sequential step 1 — must complete before scheduling/scoring/diligence updates.
    """
    pipeline    = state.get("pipeline", [])
    fund_config = state.get("fund_config", {})

    # Build pipeline management query
    sectors = ", ".join(fund_config.get("sectors", ["technology"]))
    query   = (
        f"pipeline management: active deals, stage updates, "
        f"scheduling, and follow-ups for {sectors} fund"
    )

    # Adaptive RAG: auto-selects simple/single/multi-hop based on query complexity
    rag_result = await adaptive_retrieve(
        query=query,
        namespace="fund_data",
        top_k=5,
    )

    # Enrich each pipeline deal with retrieved context
    enriched = []
    for deal in pipeline:
        enriched.append({
            **deal,
            "pipeline_context": [c["text"] for c in rag_result["context"][:2]],
            "retrieval_strategy": rag_result["strategy"],
        })

    state["pipeline"] = enriched
    return state
