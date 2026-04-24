import asyncio
from state.schema import VenturePilotState
from agents.pipeline.sub_agents.pipeline_mgmt import run_pipeline_mgmt
from agents.pipeline.sub_agents.scheduling import run_scheduling
from agents.pipeline.sub_agents.diligence_update import run_diligence_update
from agents.pipeline.sub_agents.scoring_update import run_scoring_update
from agents.pipeline.sub_agents.mentoring_needs import run_mentoring_needs


async def run_pipeline(state: VenturePilotState) -> VenturePilotState:
    """
    Supervisor — mixed pattern.
    Step 1 (sequential): pipeline_mgmt loads deal state first.
    Step 2 (parallel):   scheduling + diligence_update + scoring_update run together.
    Step 3 (conditional): mentoring_needs only after scores are refreshed.
    """
    # Step 1 — sequential: must load pipeline before updating anything
    state = await run_pipeline_mgmt(state)

    # Step 2 — parallel: three independent updates
    await asyncio.gather(
        run_scheduling(state),
        run_diligence_update(state),
        run_scoring_update(state),
    )

    # Step 3 — conditional: only if there are scored startups to evaluate
    if state.get("scored_startups"):
        state = await run_mentoring_needs(state)

    return state
