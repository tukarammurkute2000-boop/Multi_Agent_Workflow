from state.schema import VenturePilotState


async def portco_update_node(state: VenturePilotState) -> VenturePilotState:
    """Gather regular updates from portfolio companies."""
    return state


async def lp_report_node(state: VenturePilotState) -> VenturePilotState:
    """Generate annual LP reports as PDF via SendGrid."""
    return state


async def compliance_check_node(state: VenturePilotState) -> VenturePilotState:
    """Maintain compliance checks for portfolio companies."""
    return state


async def followon_fundraising_node(state: VenturePilotState) -> VenturePilotState:
    """Advise on follow-on fundraising strategy."""
    return state
