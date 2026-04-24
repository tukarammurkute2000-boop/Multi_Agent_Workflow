from state.schema import VenturePilotState
from tools.tools import generate_pdf, send_email


async def run_investor_report(state: VenturePilotState) -> VenturePilotState:
    """Generate investor-facing portfolio report as PDF and deliver via SendGrid."""
    # Parallel — independent of platform and fund manager reports
    return state
