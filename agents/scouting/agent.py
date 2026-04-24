
from state.schema import VenturePilotState
from agents.scouting.sub_agents.web_scraping import run_web_scraping
from agents.scouting.sub_agents.ai_discovery import run_ai_discovery
from agents.scouting.sub_agents.mail_outreach import run_mail_outreach
from agents.scouting.sub_agents.scoring import run_scoring
from agents.scouting.sub_agents.tech_diligence import run_tech_diligence
from agents.scouting.sub_agents.business_diligence import run_business_diligence


async def run_scouting(state: VenturePilotState):
    # Sequential: scrape → discover → outreach
    state = await run_web_scraping(state)
    state = await run_ai_discovery(state)
    state = await run_mail_outreach(state)

    # Conditional: only if applications received
    if state.get("startups"):
        state = await run_scoring(state)
        state = await run_tech_diligence(state)
        state = await run_business_diligence(state)

    return state
