from state.schema import VenturePilotState


async def thesis_node(state: VenturePilotState) -> VenturePilotState:
    """Collect fund thesis, domains, investment stage."""
    return state


async def api_keys_node(state: VenturePilotState) -> VenturePilotState:
    """Store and validate LLM + third-party API keys."""
    return state


async def forms_node(state: VenturePilotState) -> VenturePilotState:
    """Configure startup application forms."""
    return state


async def social_node(state: VenturePilotState) -> VenturePilotState:
    """Set up social media accounts and handles."""
    return state


async def scoring_node(state: VenturePilotState) -> VenturePilotState:
    """Define scoring methodology and weights."""
    return state
