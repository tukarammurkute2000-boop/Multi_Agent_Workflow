"""
LangGraph checkpointer — enables graph state persistence across invocations.

Hierarchy:
  1. PostgresSaver (if DATABASE_URL is set) — production, multi-worker safe
  2. SqliteSaver   (fallback)               — local dev, single-process
"""
from __future__ import annotations
from config.settings import DATABASE_URL

_checkpointer = None
_SQLITE_PATH  = "venture_pilot_checkpoints.db"


def get_checkpointer():
    global _checkpointer
    if _checkpointer is not None:
        return _checkpointer

    if DATABASE_URL:
        try:
            from langgraph.checkpoint.postgres import PostgresSaver
            import psycopg2
            conn = psycopg2.connect(DATABASE_URL)
            cp   = PostgresSaver(conn)
            cp.setup()          # creates tables if they don't exist
            _checkpointer = cp
            return _checkpointer
        except Exception as e:
            import warnings
            warnings.warn(f"PostgresSaver unavailable ({e}), falling back to SQLite.")

    from langgraph.checkpoint.sqlite import SqliteSaver
    _checkpointer = SqliteSaver.from_conn_string(_SQLITE_PATH)
    return _checkpointer
