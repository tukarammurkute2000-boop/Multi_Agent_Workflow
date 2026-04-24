from state.schema import VenturePilotState


async def run_followon_fundraising(state: VenturePilotState) -> VenturePilotState:
    """
    Conditional — advise on follow-on fundraising strategy.
    Only triggered when a portfolio company signals it is raising a new round.
    """
    raising = [s for s in state.get("pipeline", []) if s.get("raising_round")]
    if not raising:
        return state
    # TODO: generate fundraising strategy using LLM per company
    return state
