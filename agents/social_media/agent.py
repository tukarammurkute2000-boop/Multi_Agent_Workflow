import asyncio
from state.schema import VenturePilotState
from agents.social_media.sub_agents.post_content import run_post_content
from agents.social_media.sub_agents.manage_inbound import run_manage_inbound
from agents.social_media.sub_agents.schedule_events import run_schedule_events


async def run_social_media(state: VenturePilotState) -> VenturePilotState:
    """
    Supervisor — parallel pattern (asyncio.gather).
    All three sub-agents are independent: posting, inbound management,
    and event scheduling can all run simultaneously.
    """
    await asyncio.gather(
        run_post_content(state),
        run_manage_inbound(state),
        run_schedule_events(state),
    )
    return state
