"""
Investor Agent — Phase 4 (post Demo Day), parallel with Portfolio Agent.
RAG technique: Adaptive RAG.

Why Adaptive RAG here:
  LP reporting requires synthesising data across many companies and quarters.
  Compliance checks require cross-referencing regulatory docs with company data.
  Both are multi-hop retrieval scenarios.
"""
import asyncio
from state.schema import VenturePilotState
from agents.investor.sub_agents.portco_update import run_portco_update
from agents.investor.sub_agents.lp_report import run_lp_report
from agents.investor.sub_agents.compliance_check import run_compliance_check
from agents.investor.sub_agents.followon_fundraising import run_followon_fundraising
from rag.adaptive.pipeline import adaptive_retrieve


async def run_investor(state: VenturePilotState) -> VenturePilotState:
    """
    LP-facing investor operations with Adaptive RAG context.
    Step 1 (parallel):    portco_update + lp_report + compliance_check
    Step 2 (conditional): followon_fundraising only when relevant
    """
    # ── Pre-fetch RAG context for LP reporting ────────────────────────────────
    rag_result = await adaptive_retrieve(
        query=(
            "LP report: portfolio company updates, compliance status, "
            "annual returns, follow-on fundraising across all portfolio companies"
        ),
        namespace="fund_data",
        top_k=6,
    )
    state["fund_config"]["investor_rag_context"] = [
        c["text"] for c in rag_result["context"]
    ]

    # ── Step 1: parallel LP-facing activities ─────────────────────────────────
    await asyncio.gather(
        run_portco_update(state),
        run_lp_report(state),
        run_compliance_check(state),
    )

    # ── Step 2: conditional — LP fundraising advice when relevant ─────────────
    state = await run_followon_fundraising(state)

    return state
