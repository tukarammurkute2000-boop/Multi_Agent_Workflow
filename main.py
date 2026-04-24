"""
Venture Pilot — LangGraph Orchestration
========================================
4 Phases · 8 Agents · Sequential + Parallel + Conditional flows
+ Pinecone RAG  + Thread checkpointing  + Persistent memory  + LLM cache

Flow summary
────────────
START
  ├─⇉ onboarding     (Phase 1 · parallel)
  └─⇉ social_media   (Phase 1 · parallel)
        ↓ (fan-in join)
      web_scraping    (Phase 2 · sequential)
        ↓
      ai_discovery    (Phase 2 · sequential · CRAG + Hybrid + Rerank)
        ↓
      mail_outreach   (Phase 2 · sequential)
        ↓ ◇ conditional: applications received?
        ├─YES→ scoring (Hybrid+Rerank) → tech_diligence (Hybrid+Rerank)
        │            → business_diligence (Hybrid+Rerank)  ─┐
        └─NO──────────────────────────────────────────────────┤
                                                            ↓
                                                      phase3_start
                                          ├─⇉ pipeline   (Adaptive RAG)
                                          ├─⇉ mentoring  (MMR)
                                          └─⇉ reporting  (Autonomous RAG)
                                                ↓ (fan-in join)
                                             phase3_sync
                                                ↓ ◇ conditional: demo day complete?
                                    ├─YES→  phase4_start
                                    │         ├─⇉ portfolio  (Adaptive RAG)
                                    │         └─⇉ investor   (Adaptive RAG)
                                    └─NO→ END
"""
import asyncio
from typing import Literal

from langgraph.graph import END, START, StateGraph

from agents.investor.agent import run_investor
from agents.mentoring.agent import run_mentoring
from agents.onboarding.agent import run_onboarding
from agents.pipeline.agent import run_pipeline
from agents.portfolio.agent import run_portfolio
from agents.reporting.agent import run_reporting
from agents.scouting.sub_agents.ai_discovery import run_ai_discovery
from agents.scouting.sub_agents.business_diligence import run_business_diligence
from agents.scouting.sub_agents.mail_outreach import run_mail_outreach
from agents.scouting.sub_agents.scoring import run_scoring
from agents.scouting.sub_agents.tech_diligence import run_tech_diligence
from agents.scouting.sub_agents.web_scraping import run_web_scraping
from agents.social_media.agent import run_social_media
from memory.cache import enable_cache
from memory.checkpointer import get_checkpointer
from memory.store import get_memory_store
from memory.thread import make_config, new_thread_id
from state.schema import VenturePilotState


# ── Phase 1: Foundation nodes (PARALLEL) ────────────────────────────────────

async def onboarding_node(state: VenturePilotState) -> dict:
    updated = await run_onboarding(state)
    return {"fund_config": updated.get("fund_config", state["fund_config"]), "phase": "foundation"}


async def social_media_node(state: VenturePilotState) -> dict:
    await run_social_media(state)
    return {}


# ── Phase 2: Scouting nodes (SEQUENTIAL + CONDITIONAL) ──────────────────────

async def web_scraping_node(state: VenturePilotState) -> dict:
    updated = await run_web_scraping(state)
    return {"startups": updated.get("startups", state["startups"]), "phase": "scouting"}


async def ai_discovery_node(state: VenturePilotState) -> dict:
    # CRAG: hybrid retrieval → relevance judge → optional reformulation → rerank
    updated = await run_ai_discovery(state)
    return {"startups": updated.get("startups", state["startups"])}


async def mail_outreach_node(state: VenturePilotState) -> dict:
    updated = await run_mail_outreach(state)
    return {"startups": updated.get("startups", state["startups"])}


async def scoring_node(state: VenturePilotState) -> dict:
    # Hybrid retrieval + Re-ranking for scoring context
    updated = await run_scoring(state)
    return {"scored_startups": updated.get("scored_startups", state["scored_startups"])}


async def tech_diligence_node(state: VenturePilotState) -> dict:
    # Hybrid retrieval + Re-ranking for tech benchmarks
    updated = await run_tech_diligence(state)
    return {"scored_startups": updated.get("scored_startups", state["scored_startups"])}


async def business_diligence_node(state: VenturePilotState) -> dict:
    # Hybrid retrieval + Re-ranking for market data
    updated = await run_business_diligence(state)
    return {"scored_startups": updated.get("scored_startups", state["scored_startups"])}


# ── Phase 3: Pipeline nodes (PARALLEL) ──────────────────────────────────────

async def phase3_start_node(state: VenturePilotState) -> dict:
    return {"phase": "pipeline"}


async def pipeline_node(state: VenturePilotState) -> dict:
    # Adaptive RAG inside pipeline_mgmt sub-agent
    updated = await run_pipeline(state)
    return {
        "pipeline":           updated.get("pipeline",           state["pipeline"]),
        "demo_day_complete":  updated.get("demo_day_complete",  state["demo_day_complete"]),
    }


async def mentoring_node(state: VenturePilotState) -> dict:
    # MMR inside mentor_match sub-agent
    await run_mentoring(state)
    return {}


async def reporting_node(state: VenturePilotState) -> dict:
    # Autonomous RAG inside platform_report sub-agent
    await run_reporting(state)
    return {}


async def phase3_sync_node(state: VenturePilotState) -> dict:
    """Fan-in join: waits for pipeline, mentoring, and reporting to all complete."""
    return {}


# ── Phase 4: Post Demo Day nodes (PARALLEL) ──────────────────────────────────

async def phase4_start_node(state: VenturePilotState) -> dict:
    return {"phase": "post_demo_day"}


async def portfolio_node(state: VenturePilotState) -> dict:
    # Adaptive RAG pre-fetched at agent level
    await run_portfolio(state)
    return {}


async def investor_node(state: VenturePilotState) -> dict:
    # Adaptive RAG pre-fetched at agent level
    await run_investor(state)
    return {}


# ── Conditional routers ──────────────────────────────────────────────────────

def route_after_outreach(state: VenturePilotState) -> Literal["scoring", "phase3_start"]:
    """CONDITIONAL — application received?"""
    return "scoring" if state.get("startups") else "phase3_start"


def route_after_phase3(state: VenturePilotState) -> Literal["phase4_start", "__end__"]:
    """CONDITIONAL — demo day complete?"""
    return "phase4_start" if state.get("demo_day_complete") else END


# ── Graph construction ───────────────────────────────────────────────────────

def build_graph():
    graph = StateGraph(VenturePilotState)

    # ── Register nodes ───────────────────────────────────────────────────────
    graph.add_node("onboarding",         onboarding_node)
    graph.add_node("social_media",       social_media_node)
    graph.add_node("web_scraping",       web_scraping_node)
    graph.add_node("ai_discovery",       ai_discovery_node)
    graph.add_node("mail_outreach",      mail_outreach_node)
    graph.add_node("scoring",            scoring_node)
    graph.add_node("tech_diligence",     tech_diligence_node)
    graph.add_node("business_diligence", business_diligence_node)
    graph.add_node("phase3_start",       phase3_start_node)
    graph.add_node("pipeline",           pipeline_node)
    graph.add_node("mentoring",          mentoring_node)
    graph.add_node("reporting",          reporting_node)
    graph.add_node("phase3_sync",        phase3_sync_node)
    graph.add_node("phase4_start",       phase4_start_node)
    graph.add_node("portfolio",          portfolio_node)
    graph.add_node("investor",           investor_node)

    # ── Phase 1: Foundation — PARALLEL fan-out ───────────────────────────────
    graph.add_edge(START, "onboarding")
    graph.add_edge(START, "social_media")

    # Phase 1 → Phase 2: fan-in join
    graph.add_edge("onboarding",   "web_scraping")
    graph.add_edge("social_media", "web_scraping")

    # ── Phase 2: Scouting — SEQUENTIAL ──────────────────────────────────────
    graph.add_edge("web_scraping", "ai_discovery")
    graph.add_edge("ai_discovery", "mail_outreach")

    # Phase 2 → CONDITIONAL: applications received?
    graph.add_conditional_edges(
        "mail_outreach",
        route_after_outreach,
        {"scoring": "scoring", "phase3_start": "phase3_start"},
    )

    # Phase 2 diligence — SEQUENTIAL
    graph.add_edge("scoring",            "tech_diligence")
    graph.add_edge("tech_diligence",     "business_diligence")
    graph.add_edge("business_diligence", "phase3_start")

    # ── Phase 3: Pipeline — PARALLEL fan-out ────────────────────────────────
    graph.add_edge("phase3_start", "pipeline")
    graph.add_edge("phase3_start", "mentoring")
    graph.add_edge("phase3_start", "reporting")

    # Phase 3 → fan-in join
    graph.add_edge("pipeline",  "phase3_sync")
    graph.add_edge("mentoring", "phase3_sync")
    graph.add_edge("reporting", "phase3_sync")

    # Phase 3 → CONDITIONAL: demo day complete?
    graph.add_conditional_edges(
        "phase3_sync",
        route_after_phase3,
        {"phase4_start": "phase4_start", END: END},
    )

    # ── Phase 4: Post Demo Day — PARALLEL fan-out ────────────────────────────
    graph.add_edge("phase4_start", "portfolio")
    graph.add_edge("phase4_start", "investor")
    graph.add_edge("portfolio",    END)
    graph.add_edge("investor",     END)

    return graph.compile(
        checkpointer=get_checkpointer(),    # thread-level state persistence
        store=get_memory_store(),           # cross-thread fund/user memory
    )


# ── Entrypoint ───────────────────────────────────────────────────────────────

async def main():
    enable_cache()        # SQLite LLM cache — avoids duplicate API calls

    graph     = build_graph()
    thread_id = new_thread_id()
    config    = make_config(thread_id, user_id="default")

    result = await graph.ainvoke(
        {
            "fund_config":        {},
            "user_role":          "fund_manager",
            "user_id":            "default",
            "thread_id":          thread_id,
            "startups":           [],
            "scored_startups":    [],
            "pipeline":           [],
            "phase":              "onboarding",
            "demo_day_complete":  False,
            "messages":           [],
        },
        config=config,
    )
    return result


if __name__ == "__main__":
    asyncio.run(main())
