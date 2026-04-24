from state.schema import VenturePilotState


async def run_mentoring_needs(state: VenturePilotState) -> VenturePilotState:
    """
    Conditional — identify startups that need mentoring support.
    Runs only after scoring_update and diligence_update complete, so scores are fresh.
    """
    # Conditional: only flag if startup scored below threshold or requested help
    needs_mentoring = [s for s in state.get("scored_startups", [])
                       if s.get("score", 100) < 70 or s.get("needs_mentoring")]
    state["pipeline"] = state.get("pipeline", [])
    return state
