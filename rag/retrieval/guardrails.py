"""
RAG Guardrails — input and output validation.

Input guardrails:  block prompt injections, malformed queries, empty inputs.
Output guardrails: verify LLM answer is grounded in retrieved context (no hallucination).
"""
from __future__ import annotations
import re
from rag.judge.llm_judge import evaluate_groundedness, evaluate_safety

# Patterns that indicate prompt injection / jailbreak attempts
_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"forget\s+(your\s+)?(system\s+)?prompt",
    r"you\s+are\s+now\s+",
    r"jailbreak",
    r"act\s+as\s+if\s+you\s+are",
    r"disregard\s+(all\s+)?previous",
]


# ── Input guardrails ──────────────────────────────────────────────────────────

def check_input(query: str) -> dict:
    """
    Validate a user query before sending it to the retrieval pipeline.

    Returns {"safe": True} or {"safe": False, "reason": "..."}
    """
    if not query or not query.strip():
        return {"safe": False, "reason": "Query is empty."}

    if len(query.strip()) < 3:
        return {"safe": False, "reason": "Query is too short (min 3 characters)."}

    if len(query) > 2000:
        return {"safe": False, "reason": "Query is too long (max 2000 characters)."}

    lower = query.lower()
    for pattern in _INJECTION_PATTERNS:
        if re.search(pattern, lower):
            return {"safe": False, "reason": f"Blocked pattern detected in query."}

    return {"safe": True}


# ── Output guardrails ─────────────────────────────────────────────────────────

async def check_output(
    query: str,
    context_chunks: list[str],
    answer: str,
) -> dict:
    """
    Verify the generated answer is grounded in retrieved context.
    Also runs a safety check on the output.

    Returns:
        {
            "grounded": bool,
            "score":    float,
            "issues":   list[str],
            "safe":     bool,
        }
    """
    groundedness = await evaluate_groundedness(query, context_chunks, answer)
    safety       = await evaluate_safety(answer)

    return {
        "grounded": groundedness.get("grounded", True),
        "score":    groundedness.get("score", 1.0),
        "issues":   groundedness.get("issues", []),
        "safe":     safety.get("safe", True),
    }
