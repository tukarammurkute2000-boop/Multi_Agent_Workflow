from state.schema import VenturePilotState
from tools.tools import scrape_startups


async def run_web_scraping(state: VenturePilotState) -> VenturePilotState:
    """Scrape startup databases via Apify."""
    results = await scrape_startups(state["fund_config"])
    state["startups"] = results
    return state
