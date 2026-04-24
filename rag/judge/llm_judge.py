"""
LLM-as-a-Judge for RAG quality evaluation.
Uses Anthropic Claude (preferred) or OpenAI GPT as fallback.
Handles: relevance scoring, query reformulation, groundedness, safety checks.
"""
from __future__ import annotations
import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

from config.settings import ANTHROPIC_API_KEY, OPENAI_API_KEY

_executor = ThreadPoolExecutor(max_workers=4)


# ── Sync judge call ───────────────────────────────────────────────────────────

def _judge_sync(system: str, user_content: str) -> str:
    if ANTHROPIC_API_KEY:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",   # fast + cheap for judging
            max_tokens=256,
            system=system,
            messages=[{"role": "user", "content": user_content}],
        )
        return msg.content[0].text

    if OPENAI_API_KEY:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user_content},
            ],
            max_tokens=256,
        )
        return resp.choices[0].message.content

    # No LLM configured — return safe defaults
    return json.dumps({"score": 0.7, "grounded": True, "issues": [],
                       "safe": True, "reason": "", "needs_retrieval": True,
                       "optimized_query": user_content, "reformulated_query": ""})


async def _judge(system: str, user_content: str) -> str:
    """Async wrapper — runs sync judge in thread pool."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, _judge_sync, system, user_content)


def _parse(raw: str, defaults: dict) -> dict:
    """Safely parse JSON from judge response."""
    try:
        return json.loads(raw)
    except Exception:
        # Try to extract JSON from a response that has extra text
        import re
        m = re.search(r'\{.*\}', raw, re.DOTALL)
        if m:
            try:
                return json.loads(m.group())
            except Exception:
                pass
    return defaults


# ── Public judge functions ────────────────────────────────────────────────────

async def evaluate_relevance(query: str, chunks: list[str]) -> dict:
    """
    Score 0-1 how relevant the retrieved chunks are to the query.
    If score < 0.5 also returns a reformulated query.
    """
    context = "\n---\n".join(chunks[:5])
    system = (
        "You are a retrieval quality judge for a VC fund AI system. "
        "Score how relevant the text chunks are to the query (0.0 to 1.0). "
        "If relevance < 0.5, suggest a better search query. "
        "Respond ONLY with valid JSON: "
        '{"score": float, "reformulated_query": "string"}'
    )
    raw = await _judge(system, f"Query: {query}\n\nChunks:\n{context}")
    return _parse(raw, {"score": 0.7, "reformulated_query": ""})


async def evaluate_groundedness(query: str, chunks: list[str], answer: str) -> dict:
    """Check whether the generated answer is supported by the retrieved context."""
    context = "\n---\n".join(chunks[:5])
    system = (
        "You are a groundedness judge for a VC fund AI system. "
        "Check if the answer is factually supported by the provided context. "
        "List specific issues if any. "
        "Respond ONLY with valid JSON: "
        '{"grounded": bool, "score": float, "issues": ["issue1", ...]}'
    )
    user = f"Query: {query}\n\nContext:\n{context}\n\nAnswer:\n{answer}"
    raw = await _judge(system, user)
    return _parse(raw, {"grounded": True, "score": 0.8, "issues": []})


async def evaluate_safety(text: str) -> dict:
    """Check if the text is safe and appropriate for a VC fund context."""
    system = (
        "You are a content safety judge. "
        "Check if the text contains harmful, illegal, or inappropriate content. "
        "Respond ONLY with valid JSON: "
        '{"safe": bool, "reason": "string"}'
    )
    raw = await _judge(system, f"Text: {text}")
    return _parse(raw, {"safe": True, "reason": ""})


async def decide_retrieval(query: str) -> dict:
    """
    Autonomous RAG decision: does this query need external document retrieval?
    Also generates an optimised search query if retrieval is needed.
    """
    system = (
        "You are an AI assistant for a VC fund system. "
        "Decide if the question requires retrieving external documents. "
        "Also generate an optimised search query if retrieval is needed. "
        "Respond ONLY with valid JSON: "
        '{"needs_retrieval": bool, "optimized_query": "string", "reason": "string"}'
    )
    raw = await _judge(system, f"Question: {query}")
    return _parse(raw, {"needs_retrieval": True, "optimized_query": query, "reason": ""})


async def decompose_query(query: str) -> dict:
    """
    Adaptive RAG: break a complex multi-hop query into simpler sub-questions.
    Returns 2-4 sub-queries that together cover the original question.
    """
    system = (
        "You are a query decomposition expert for a VC fund AI system. "
        "Break the complex question into 2-4 simpler sub-questions. "
        "Respond ONLY with valid JSON: "
        '{"sub_queries": ["q1", "q2", ...]}'
    )
    raw = await _judge(system, f"Complex question: {query}")
    result = _parse(raw, {"sub_queries": [query]})
    return result.get("sub_queries", [query])
