from state.schema import VenturePilotState
from db.supabase_client import get_supabase


async def run_portco_update(state: VenturePilotState) -> VenturePilotState:
    """Gather regular operational updates from portfolio companies into Supabase."""
    # Parallel — independent of LP reporting and compliance
    return state
