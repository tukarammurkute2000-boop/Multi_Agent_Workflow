import asyncio
from state.schema import VenturePilotState
from agents.mentoring.sub_agents.mentor_match import run_mentor_match
from agents.mentoring.sub_agents.investor_intro import run_investor_intro
from agents.mentoring.sub_agents.demo_day import run_demo_day
from agents.mentoring.sub_agents.compliance import run_compliance
from agents.mentoring.sub_agents.personalized_mentoring import run_personalized_mentoring


async def run_mentoring(state: VenturePilotState) -> VenturePilotState:
    """
    Supervisor — mixed pattern.
    Step 1 (parallel):    mentor_match + investor_intro run together (independent enrichment).
    Step 2 (sequential):  demo_day waits for both — needs mentor + investor lists to invite.
    Step 3 (parallel):    compliance + personalized_mentoring run together after demo_day.
    """
    # Step 1 — parallel: match mentors and identify investor intros simultaneously
    await asyncio.gather(
        run_mentor_match(state),
        run_investor_intro(state),
    )

    # Step 2 — sequential: demo day logistics need the above lists complete
    state = await run_demo_day(state)

    # Step 3 — parallel: compliance checks and mentoring plans are independent
    await asyncio.gather(
        run_compliance(state),
        run_personalized_mentoring(state),
    )

    return state
