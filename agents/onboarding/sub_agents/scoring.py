from state.schema import VenturePilotState


async def run_scoring_setup(state: VenturePilotState) -> VenturePilotState:
    """Define scoring methodology: weights, rubric, pass/fail thresholds."""
    # Sequential step 5 — scoring config saved to Supabase fund_config table
    state["fund_config"]["scoring_weights"] = {}
    return state
