from state.schema import VenturePilotState


async def run_api_keys(state: VenturePilotState) -> VenturePilotState:
    """Store and validate LLM + third-party API keys for the fund's account."""
    # Sequential step 2 — runs after thesis so keys are scoped to fund config
    return state
