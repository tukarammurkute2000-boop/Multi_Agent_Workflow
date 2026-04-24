from state.schema import VenturePilotState


async def pipeline_mgmt_node(state: VenturePilotState) -> VenturePilotState:
    """Manage deal flow stages in Supabase pipeline table."""
    return state


async def scheduling_node(state: VenturePilotState) -> VenturePilotState:
    """Schedule meetings and calls via Google Calendar."""
    return state


async def diligence_update_node(state: VenturePilotState) -> VenturePilotState:
    """Update business and tech diligence records."""
    return state


async def scoring_update_node(state: VenturePilotState) -> VenturePilotState:
    """Refresh startup scores as new data arrives."""
    return state


async def identify_mentoring_needs_node(state: VenturePilotState) -> VenturePilotState:
    """Flag startups that need mentoring support."""
    return state
