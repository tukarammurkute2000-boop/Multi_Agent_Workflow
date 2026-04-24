import asyncio
from state.schema import VenturePilotState
from agents.onboarding.agent import run_onboarding
from agents.social_media.agent import run_social_media
from agents.scouting.agent import run_scouting
from agents.pipeline.agent import run_pipeline
from agents.mentoring.agent import run_mentoring
from agents.reporting.agent import run_reporting
from agents.portfolio.agent import run_portfolio
from agents.investor.agent import run_investor


async def run_orchestrator():
    state = VenturePilotState(fund_config={}, user_role="fund_manager",
                               startups=[], scored_startups=[], pipeline=[],
                               phase="onboarding", demo_day_complete=False, messages=[])

    # Phase 1 — Foundation (onboarding sequential, then social media parallel)
    await run_onboarding(state)
    await run_social_media(state)

    # Phase 2 — Scouting (sequential + conditional)
    await run_scouting(state)

    # Phase 3 — Pipeline, Mentoring, Reporting in parallel
    await asyncio.gather(
        run_pipeline(state),
        run_mentoring(state),
        run_reporting(state),
    )

    # Phase 4 — Post Demo Day (triggered after demo_day_complete)
    if state["demo_day_complete"]:
        await asyncio.gather(
            run_portfolio(state),
            run_investor(state),
        )
