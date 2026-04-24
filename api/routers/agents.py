from fastapi import APIRouter, HTTPException

from api.models import AgentRunRequest, AgentRunResponse
from state.schema import VenturePilotState

router = APIRouter(prefix="/api/v1/agents", tags=["Agents"])


def _to_state(req: AgentRunRequest) -> VenturePilotState:
    return VenturePilotState(
        fund_config=req.fund_config,
        user_role=req.user_role,
        startups=req.startups,
        scored_startups=req.scored_startups,
        pipeline=req.pipeline,
        phase=req.phase,
        demo_day_complete=req.demo_day_complete,
        messages=[],
    )


# ── Phase 1 ──────────────────────────────────────────────────────────────────

@router.post("/onboarding", response_model=AgentRunResponse,
             summary="Run the Onboarding agent (sequential sub-agents)")
async def run_onboarding(req: AgentRunRequest):
    from agents.onboarding.agent import run_onboarding as _run
    result = await _run(_to_state(req))
    return AgentRunResponse(data={
        "fund_config": result.get("fund_config", {}),
        "phase": "foundation",
    })


@router.post("/social-media", response_model=AgentRunResponse,
             summary="Run the Social Media agent (parallel sub-agents)")
async def run_social_media(req: AgentRunRequest):
    from agents.social_media.agent import run_social_media as _run
    await _run(_to_state(req))
    return AgentRunResponse()


# ── Phase 2 ──────────────────────────────────────────────────────────────────

@router.post("/scouting", response_model=AgentRunResponse,
             summary="Run the full Scouting flow (sequential + conditional diligence)")
async def run_scouting(req: AgentRunRequest):
    from agents.scouting.agent import run_scouting as _run
    result = await _run(_to_state(req))
    return AgentRunResponse(data={
        "startups": result.get("startups", []),
        "scored_startups": result.get("scored_startups", []),
    })


@router.post("/scouting/scrape", response_model=AgentRunResponse,
             summary="Run only the Web Scraping sub-agent")
async def run_web_scraping(req: AgentRunRequest):
    from agents.scouting.sub_agents.web_scraping import run_web_scraping as _run
    result = await _run(_to_state(req))
    return AgentRunResponse(data={"startups": result.get("startups", [])})


@router.post("/scouting/score", response_model=AgentRunResponse,
             summary="Run only the Scoring sub-agent")
async def run_scoring(req: AgentRunRequest):
    from agents.scouting.sub_agents.scoring import run_scoring as _run
    result = await _run(_to_state(req))
    return AgentRunResponse(data={"scored_startups": result.get("scored_startups", [])})


@router.post("/scouting/tech-diligence", response_model=AgentRunResponse,
             summary="Run only the Tech Diligence sub-agent")
async def run_tech_diligence(req: AgentRunRequest):
    from agents.scouting.sub_agents.tech_diligence import run_tech_diligence as _run
    result = await _run(_to_state(req))
    return AgentRunResponse(data={"scored_startups": result.get("scored_startups", [])})


@router.post("/scouting/business-diligence", response_model=AgentRunResponse,
             summary="Run only the Business Diligence sub-agent")
async def run_business_diligence(req: AgentRunRequest):
    from agents.scouting.sub_agents.business_diligence import run_business_diligence as _run
    result = await _run(_to_state(req))
    return AgentRunResponse(data={"scored_startups": result.get("scored_startups", [])})


# ── Phase 3 ──────────────────────────────────────────────────────────────────

@router.post("/pipeline", response_model=AgentRunResponse,
             summary="Run the Pipeline agent (sequential + parallel sub-agents)")
async def run_pipeline(req: AgentRunRequest):
    from agents.pipeline.agent import run_pipeline as _run
    result = await _run(_to_state(req))
    return AgentRunResponse(data={
        "pipeline": result.get("pipeline", []),
        "demo_day_complete": result.get("demo_day_complete", False),
    })


@router.post("/mentoring", response_model=AgentRunResponse,
             summary="Run the Mentoring/Program agent")
async def run_mentoring(req: AgentRunRequest):
    from agents.mentoring.agent import run_mentoring as _run
    await _run(_to_state(req))
    return AgentRunResponse()


@router.post("/reporting", response_model=AgentRunResponse,
             summary="Run the Reporting agent (always-on, generates all reports)")
async def run_reporting(req: AgentRunRequest):
    from agents.reporting.agent import run_reporting as _run
    await _run(_to_state(req))
    return AgentRunResponse()


# ── Phase 4 ──────────────────────────────────────────────────────────────────

@router.post("/portfolio", response_model=AgentRunResponse,
             summary="Run the Portfolio agent (post Demo Day)")
async def run_portfolio(req: AgentRunRequest):
    if not req.demo_day_complete:
        raise HTTPException(status_code=422, detail="demo_day_complete must be true to run the Portfolio agent")
    from agents.portfolio.agent import run_portfolio as _run
    await _run(_to_state(req))
    return AgentRunResponse()


@router.post("/investor", response_model=AgentRunResponse,
             summary="Run the Investor agent (post Demo Day)")
async def run_investor(req: AgentRunRequest):
    if not req.demo_day_complete:
        raise HTTPException(status_code=422, detail="demo_day_complete must be true to run the Investor agent")
    from agents.investor.agent import run_investor as _run
    await _run(_to_state(req))
    return AgentRunResponse()
