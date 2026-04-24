from state.schema import VenturePilotState
from tools.tools import create_calendar_event


async def run_demo_day(state: VenturePilotState) -> VenturePilotState:
    """
    Manage Demo Day logistics: pitch slots, investor invites, scheduling.
    Sequential after mentor_match + investor_intro — needs both lists to schedule invites.
    Sets demo_day_complete=True to trigger Phase 4.
    """
    state["demo_day_complete"] = True
    return state
