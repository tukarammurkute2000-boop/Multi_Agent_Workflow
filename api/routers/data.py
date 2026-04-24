from typing import Any

from fastapi import APIRouter, HTTPException

from api.models import StateResponse

router = APIRouter(prefix="/api/v1", tags=["Data"])

# Lightweight in-memory store for current system state.
# Replace reads/writes here with Supabase calls once the DB layer is wired.
_store: dict[str, Any] = {
    "phase": "onboarding",
    "fund_config": {},
    "startups": [],
    "scored_startups": [],
    "pipeline": [],
    "demo_day_complete": False,
}


# ── State ────────────────────────────────────────────────────────────────────

@router.get("/state", response_model=StateResponse,
            summary="Get the current system state summary")
async def get_state():
    return StateResponse(
        phase=_store["phase"],
        startups_count=len(_store["startups"]),
        scored_count=len(_store["scored_startups"]),
        pipeline_count=len(_store["pipeline"]),
        demo_day_complete=_store["demo_day_complete"],
        fund_config=_store["fund_config"],
    )


# ── Startups ─────────────────────────────────────────────────────────────────

@router.get("/startups", response_model=list[dict[str, Any]],
            summary="List all discovered startups")
async def list_startups():
    return _store["startups"]


@router.get("/startups/{startup_id}", summary="Get a single startup by ID")
async def get_startup(startup_id: str):
    match = next((s for s in _store["startups"] if s.get("id") == startup_id), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Startup '{startup_id}' not found")
    return match


# ── Scored startups ───────────────────────────────────────────────────────────

@router.get("/scored-startups", response_model=list[dict[str, Any]],
            summary="List startups that have completed scoring and diligence")
async def list_scored_startups():
    return _store["scored_startups"]


@router.get("/scored-startups/{startup_id}", summary="Get scored startup details")
async def get_scored_startup(startup_id: str):
    match = next((s for s in _store["scored_startups"] if s.get("id") == startup_id), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Scored startup '{startup_id}' not found")
    return match


# ── Pipeline ─────────────────────────────────────────────────────────────────

@router.get("/pipeline", response_model=list[dict[str, Any]],
            summary="List all deals in the active pipeline")
async def get_pipeline():
    return _store["pipeline"]


@router.get("/pipeline/{deal_id}", summary="Get a single deal from the pipeline")
async def get_deal(deal_id: str):
    match = next((d for d in _store["pipeline"] if d.get("id") == deal_id), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Deal '{deal_id}' not found")
    return match
