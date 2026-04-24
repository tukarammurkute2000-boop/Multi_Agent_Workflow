from state.schema import VenturePilotState
from tools.tools import generate_pdf, send_email


async def run_lp_report(state: VenturePilotState) -> VenturePilotState:
    """Generate annual LP report as PDF and deliver to limited partners via SendGrid."""
    # Parallel — independent of portco updates and compliance checks
    return state
