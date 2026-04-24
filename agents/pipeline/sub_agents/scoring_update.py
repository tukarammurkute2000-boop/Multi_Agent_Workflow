from state.schema import VenturePilotState


async def run_scoring_update(state: VenturePilotState) -> VenturePilotState:
    """
    Refresh startup scores using latest diligence data and fund thesis alignment.
    Runs in parallel with scheduling and diligence_update.
    """
    return state
