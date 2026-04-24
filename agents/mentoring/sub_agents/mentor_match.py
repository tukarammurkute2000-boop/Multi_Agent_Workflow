"""
Mentor Match sub-agent — Phase 3, Mentoring.
RAG technique: Hybrid Retrieval + MMR.

Why MMR here:
  Without MMR, the top-5 retrieved mentors are often from the same background
  (e.g., all ex-Google SWEs for a HealthTech startup).
  MMR enforces diversity → mentor pool covers different angles
  (domain expert, regulatory, go-to-market, technical, investor-network).
"""
from state.schema import VenturePilotState
from rag.retrieval.hybrid import hybrid_search
from rag.retrieval.mmr import mmr_rerank


async def run_mentor_match(state: VenturePilotState) -> VenturePilotState:
    """
    AI-powered mentor matching with MMR diversity.
    Runs in parallel with investor_intro — both are independent enrichment tasks.
    """
    scored_startups = state.get("scored_startups", [])

    if not scored_startups:
        return state

    updated = []
    for startup in scored_startups:
        name    = startup.get("name",   "startup")
        sector  = startup.get("sector", "technology")
        stage   = startup.get("stage",  "early-stage")
        query   = f"mentor expert for {stage} {sector} startup {name}"

        # Step 1: Hybrid retrieval — broad candidate pool from mentor_profiles namespace
        candidates = hybrid_search(query, top_k=20, namespace="mentor_profiles")

        # Step 2: MMR — ensure diverse mentor backgrounds (λ=0.5 balances relevance + diversity)
        diverse_mentors = mmr_rerank(query, candidates, top_k=5, lambda_=0.5)

        updated.append({
            **startup,
            "matched_mentors": [
                {
                    "text":     m["text"],
                    "score":    m["score"],
                    "metadata": m["metadata"],
                }
                for m in diverse_mentors
            ],
        })

    state["scored_startups"] = updated
    return state
