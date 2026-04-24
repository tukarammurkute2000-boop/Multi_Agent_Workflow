"""
Reporting Agent — Phase 3 (always-on, parallel).
RAG technique: Autonomous RAG.

Why Autonomous RAG here:
  A report has many sections. Some need external data (deal flow stats,
  market commentary) and some don't (standard boilerplate, formatting).
  Autonomous RAG lets the LLM decide per-section whether to retrieve,
  avoiding unnecessary Pinecone queries for content the LLM already knows.
"""
import asyncio
from state.schema import VenturePilotState
from agents.reporting.sub_agents.platform_report import run_platform_report
from agents.reporting.sub_agents.investor_report import run_investor_report
from agents.reporting.sub_agents.fund_manager_report import run_fund_manager_report


async def run_reporting(state: VenturePilotState) -> VenturePilotState:
    """
    Always-on background agent.
    All three reports are independent — run in parallel.
    Each sub-agent uses Autonomous RAG internally.
    """
    await asyncio.gather(
        run_platform_report(state),
        run_investor_report(state),
        run_fund_manager_report(state),
    )
    return state
