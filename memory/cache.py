"""
LLM response cache — avoids duplicate API calls for identical prompts.

Hierarchy:
  SQLiteCache  — persists across restarts (default for dev)
  InMemoryCache — lost on restart, fastest (for testing)

Call enable_cache() once at application startup (in main.py or server.py).
"""
from __future__ import annotations

_enabled = False


def enable_cache(use_sqlite: bool = True, db_path: str = "llm_cache.db") -> None:
    """
    Enable LangChain's global LLM cache.
    Must be called before any LangChain LLM is instantiated.
    """
    global _enabled
    if _enabled:
        return

    from langchain_core.globals import set_llm_cache
    if use_sqlite:
        from langchain_community.cache import SQLiteCache
        set_llm_cache(SQLiteCache(database_path=db_path))
    else:
        from langchain_community.cache import InMemoryCache
        set_llm_cache(InMemoryCache())

    _enabled = True
