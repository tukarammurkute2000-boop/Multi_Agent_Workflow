from state.schema import VenturePilotState
from tools.tools import send_email


async def run_mail_outreach(state: VenturePilotState) -> VenturePilotState:
    """Send personalised outreach emails via SendGrid."""
    return state
