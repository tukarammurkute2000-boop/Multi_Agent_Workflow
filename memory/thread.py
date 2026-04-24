"""
Thread ID management for LangGraph.

Each conversation / graph invocation gets a unique thread_id.
The checkpointer uses thread_id to store and restore state snapshots,
enabling mid-run resume and full conversation history.
"""
from __future__ import annotations
import uuid


def new_thread_id() -> str:
    """Generate a new unique thread ID."""
    return str(uuid.uuid4())


def make_config(
    thread_id: str,
    user_id: str = "",
    recursion_limit: int = 50,
) -> dict:
    """
    Build a LangGraph run config dict.
    Pass this as the `config` argument to graph.ainvoke() / graph.invoke().
    """
    return {
        "configurable": {
            "thread_id": thread_id,
            "user_id":   user_id,
        },
        "recursion_limit": recursion_limit,
    }
