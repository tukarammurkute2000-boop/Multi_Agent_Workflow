from state.schema import VenturePilotState


async def run_ongoing_mentoring(state: VenturePilotState) -> VenturePilotState:
    """Deliver ongoing post-demo-day mentoring sessions to portfolio companies."""
    # Parallel — independent of investor intros and report updates
    return state
