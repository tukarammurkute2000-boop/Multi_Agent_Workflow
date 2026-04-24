from state.schema import VenturePilotState


async def run_compliance_check(state: VenturePilotState) -> VenturePilotState:
    """Maintain ongoing compliance checks for portfolio companies (legal, regulatory, IP)."""
    # Parallel — independent of LP reporting and portco updates
    return state
