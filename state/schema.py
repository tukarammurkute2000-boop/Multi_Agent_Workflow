from typing import Any
from langgraph.graph import MessagesState


class VenturePilotState(MessagesState):
    # ── Identity ──────────────────────────────────────────────────────────────
    user_id:   str
    thread_id: str
    user_role: str

    # ── Fund config ───────────────────────────────────────────────────────────
    fund_config: dict[str, Any]

    # ── Deal data ─────────────────────────────────────────────────────────────
    startups:        list[dict]
    scored_startups: list[dict]
    pipeline:        list[dict]

    # ── Phase control ─────────────────────────────────────────────────────────
    phase:              str
    demo_day_complete:  bool
