"""
Portfolio Agent — Phase 4 (post Demo Day), parallel with Investor Agent.
RAG technique: Adaptive RAG.

Why Adaptive RAG here:
  Post-Demo Day portfolio queries span multiple companies, time periods,
  and data sources (mentoring notes, investor intros, update reports,
  fundraising status). Multi-hop retrieval is essential.
"""
import asyncio
from state.schema import VenturePilotState
from agents.portfolio.sub_agents.mentoring import run_ongoing_mentoring
from agents.portfolio.sub_agents.investor_intro import run_investor_intro
from agents.portfolio.sub_agents.update_reports import run_update_reports
from agents.portfolio.sub_agents.followon_fundraising import run_followon_fundraising
from rag.adaptive.pipeline import adaptive_retrieve


async def run_portfolio(state: VenturePilotState) -> VenturePilotState:
    """
    Post Demo Day portfolio management with Adaptive RAG.
    Step 1 (parallel):    mentoring + investor_intro + update_reports
    Step 2 (conditional): followon_fundraising only for actively raising companies
    """
    # ── Pre-fetch RAG context for portfolio operations ────────────────────────
    rag_result = await adaptive_retrieve(
        query=(
            "portfolio company updates, mentoring progress, investor introductions, "
            "follow-on fundraising status across all portfolio companies"
        ),
        namespace="fund_data",
        top_k=6,
    )
    state["fund_config"]["portfolio_rag_context"] = [
        c["text"] for c in rag_result["context"]
    ]

    # ── Step 1: parallel independent activities ───────────────────────────────
    await asyncio.gather(
        run_ongoing_mentoring(state),
        run_investor_intro(state),
        run_update_reports(state),
    )

    # ── Step 2: conditional — only for actively raising companies ─────────────
    state = await run_followon_fundraising(state)

    return state
