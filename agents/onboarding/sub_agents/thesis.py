from state.schema import VenturePilotState


async def run_thesis(state: VenturePilotState) -> VenturePilotState:
    """Collect fund thesis: investment stage, sectors, geographies, check size."""
    # Sequential step 1 — must run first; all other onboarding depends on thesis
    state["fund_config"]["thesis"] = {}
    return state
