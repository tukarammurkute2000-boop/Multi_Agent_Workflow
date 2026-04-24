from state.schema import VenturePilotState


async def run_followon_fundraising(state: VenturePilotState) -> VenturePilotState:
    """
    Conditional — LP-side follow-on fundraising strategy.
    Only triggered when a PortCo is raising a new round requiring LP participation.
    """
    raising = [s for s in state.get("pipeline", []) if s.get("raising_round")]
    if not raising:
        return state
    # TODO: generate LP-specific fundraising advisory using LLM
    return state
