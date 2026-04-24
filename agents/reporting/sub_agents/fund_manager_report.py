from state.schema import VenturePilotState
from tools.tools import generate_pdf


async def run_fund_manager_report(state: VenturePilotState) -> VenturePilotState:
    """Generate fund manager dashboard data: KPIs, portfolio health, next actions."""
    # Parallel — independent of investor and platform reports
    return state
