from state.schema import VenturePilotState
from tools.tools import create_calendar_event


async def run_scheduling(state: VenturePilotState) -> VenturePilotState:
    """
    Scheduling sub-agent — books founder calls, IC meetings, and follow-ups.
    Runs in parallel with diligence_update and scoring_update after pipeline_mgmt loads.
    """
    return state
