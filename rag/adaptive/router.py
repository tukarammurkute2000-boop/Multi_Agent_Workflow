"""
Query complexity router for Adaptive RAG.
Classifies each incoming query into one of three complexity tiers,
which determines the retrieval strategy used.
"""
from __future__ import annotations
from enum import Enum


class QueryComplexity(str, Enum):
    SIMPLE    = "simple"       # answer directly from LLM knowledge — no retrieval
    SINGLE    = "single"       # one hybrid-search + rerank pass
    MULTI_HOP = "multi_hop"    # decompose → multiple retrieval rounds → synthesise


# ── Rule-based heuristics (fast, no LLM call needed) ─────────────────────────

_SIMPLE_STARTERS = (
    "what is", "define", "who is", "when was", "what does", "list",
    "name the", "spell", "how do you spell",
)

_MULTI_HOP_KEYWORDS = (
    "compare", "across all", "relationship between", "both", "and also",
    "every portfolio", "all startups", "which ones have", "after demo day",
    "given that", "based on all", "combined",
)


def classify_query(query: str) -> QueryComplexity:
    """
    Fast rule-based classifier — no LLM call needed.

    Simple:    very short queries or definitional starters
    Multi-hop: relational / comparative / aggregation queries
    Single:    everything else (the common case)
    """
    q = query.lower().strip()
    words = q.split()

    # Very short → probably simple
    if len(words) <= 5:
        return QueryComplexity.SIMPLE

    # Definitional starters → simple
    if any(q.startswith(s) for s in _SIMPLE_STARTERS):
        return QueryComplexity.SIMPLE

    # Relational / aggregation → multi-hop
    if any(kw in q for kw in _MULTI_HOP_KEYWORDS):
        return QueryComplexity.MULTI_HOP

    return QueryComplexity.SINGLE
