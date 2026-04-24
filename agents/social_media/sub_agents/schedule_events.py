from state.schema import VenturePilotState
from tools.tools import create_calendar_event


async def run_schedule_events(state: VenturePilotState) -> VenturePilotState:
    """Schedule fund events, webinars, and office hours via Google Calendar."""
    return state
