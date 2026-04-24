from typing import Any, Optional
from pydantic import BaseModel, Field


# ── Shared primitives ────────────────────────────────────────────────────────

class FundConfig(BaseModel):
    name: str = ""
    thesis: dict[str, Any] = Field(default_factory=dict)
    sectors: list[str] = Field(default_factory=list)
    stages: list[str] = Field(default_factory=list)
    geographies: list[str] = Field(default_factory=list)
    check_size_min: int = 0
    check_size_max: int = 0


# ── Orchestration ────────────────────────────────────────────────────────────

class RunRequest(BaseModel):
    fund_config: FundConfig = Field(default_factory=FundConfig)
    user_role: str = "fund_manager"
    demo_day_complete: bool = False


class RunStatus(BaseModel):
    run_id: str
    status: str          # pending | running | completed | failed
    phase: str
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None


# ── Agent ────────────────────────────────────────────────────────────────────

class AgentRunRequest(BaseModel):
    fund_config: dict[str, Any] = Field(default_factory=dict)
    user_role: str = "fund_manager"
    startups: list[dict[str, Any]] = Field(default_factory=list)
    scored_startups: list[dict[str, Any]] = Field(default_factory=list)
    pipeline: list[dict[str, Any]] = Field(default_factory=list)
    phase: str = "onboarding"
    demo_day_complete: bool = False


class AgentRunResponse(BaseModel):
    status: str = "completed"
    data: dict[str, Any] = Field(default_factory=dict)


# ── Data ─────────────────────────────────────────────────────────────────────

class StateResponse(BaseModel):
    phase: str
    startups_count: int
    scored_count: int
    pipeline_count: int
    demo_day_complete: bool
    fund_config: dict[str, Any]


# ── Health ───────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
    services: dict[str, str] = Field(default_factory=dict)
