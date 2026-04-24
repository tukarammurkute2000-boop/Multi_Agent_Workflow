from state.schema import VenturePilotState
from agents.onboarding.sub_agents.thesis import run_thesis
from agents.onboarding.sub_agents.api_keys import run_api_keys
from agents.onboarding.sub_agents.forms import run_forms
from agents.onboarding.sub_agents.social import run_social
from agents.onboarding.sub_agents.scoring import run_scoring_setup


async def run_onboarding(state: VenturePilotState) -> VenturePilotState:
    """
    Supervisor — sequential pattern.
    Each step depends on the previous: thesis → keys → forms → social → scoring.
    """
    state = await run_thesis(state)
    state = await run_api_keys(state)
    state = await run_forms(state)
    state = await run_social(state)
    state = await run_scoring_setup(state)
    return state
