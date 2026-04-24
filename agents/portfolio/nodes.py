from state.schema import VenturePilotState


async def mentoring_node(state: VenturePilotState) -> VenturePilotState:
    """Ongoing post-demo-day mentoring for portfolio companies."""
    return state


async def investor_intro_node(state: VenturePilotState) -> VenturePilotState:
    """Continuous investor introductions for portfolio companies."""
    return state


async def update_reports_node(state: VenturePilotState) -> VenturePilotState:
    """Manage monthly and quarterly portfolio update reports."""
    return state


async def followon_fundraising_node(state: VenturePilotState) -> VenturePilotState:
    """Support follow-on fundraising strategy for portfolio companies."""
    return state
