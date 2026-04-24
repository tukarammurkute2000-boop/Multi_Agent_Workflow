"""
LangGraph persistent memory store — cross-thread memory.

Unlike the checkpointer (which stores per-thread graph state snapshots),
the memory store holds information that should persist ACROSS threads:
  - Fund configuration confirmed by the fund manager
  - User preferences
  - Historical deal notes

Namespace conventions:
  ("fund",  fund_id)  — fund-level data
  ("user",  user_id)  — user preferences
  ("deals", deal_id)  — deal notes and history
"""
from __future__ import annotations
from langgraph.store.memory import InMemoryStore

_store: InMemoryStore | None = None


def get_memory_store() -> InMemoryStore:
    global _store
    if _store is None:
        _store = InMemoryStore()
    return _store


# ── Fund memory ───────────────────────────────────────────────────────────────

def save_fund_memory(fund_id: str, key: str, value: dict) -> None:
    get_memory_store().put(namespace=("fund", fund_id), key=key, value=value)


def load_fund_memory(fund_id: str, key: str) -> dict | None:
    item = get_memory_store().get(namespace=("fund", fund_id), key=key)
    return item.value if item else None


# ── User memory ───────────────────────────────────────────────────────────────

def save_user_memory(user_id: str, key: str, value: dict) -> None:
    get_memory_store().put(namespace=("user", user_id), key=key, value=value)


def load_user_memory(user_id: str, key: str) -> dict | None:
    item = get_memory_store().get(namespace=("user", user_id), key=key)
    return item.value if item else None


# ── Deal memory ───────────────────────────────────────────────────────────────

def save_deal_memory(deal_id: str, key: str, value: dict) -> None:
    get_memory_store().put(namespace=("deals", deal_id), key=key, value=value)


def load_deal_memory(deal_id: str, key: str) -> dict | None:
    item = get_memory_store().get(namespace=("deals", deal_id), key=key)
    return item.value if item else None
