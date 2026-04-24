"""
Platform Report sub-agent.
RAG technique: Autonomous RAG — retrieves only sections that need external data.
"""
from state.schema import VenturePilotState
from rag.adaptive.autonomous import autonomous_retrieve

_REPORT_SECTIONS = [
    "deal flow metrics and pipeline conversion rates",
    "portfolio company performance overview",
    "market activity and sector trends",
]


async def run_platform_report(state: VenturePilotState) -> VenturePilotState:
    """Generate platform-wide analytics with Autonomous RAG context."""
    report_context = {}

    for section in _REPORT_SECTIONS:
        result = await autonomous_retrieve(
            query=f"platform report section: {section}",
            namespace="fund_data",
            top_k=4,
        )
        report_context[section] = {
            "retrieved":  result["needs_retrieval"],
            "context":    [c["text"] for c in result["context"]],
            "query_used": result["optimized_query"],
        }

    # Attach to fund_config for downstream LLM report generation
    state["fund_config"].setdefault("reports", {})["platform"] = report_context
    return state
