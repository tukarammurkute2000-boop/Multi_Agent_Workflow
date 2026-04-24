"""
MMR — Maximal Marginal Relevance.

Problem with Top-K: if the 10 best chunks are all nearly identical, the LLM
receives redundant context and misses other angles.

MMR solves this with a diversity penalty:
  score(c) = λ·sim(c, query) − (1−λ)·max_sim(c, already_selected)

  λ → 1  : pure relevance  (like regular top-k)
  λ → 0  : pure diversity
  λ = 0.5: balanced (recommended default for mentor matching, diligence)
"""
from __future__ import annotations
import numpy as np
from rag.embeddings.encoder import encode_query, encode_documents


def mmr_rerank(
    query: str,
    candidates: list[dict],
    top_k: int = 5,
    lambda_: float = 0.5,
) -> list[dict]:
    """
    Select top_k chunks from candidates using MMR.

    Args:
        query:      original user query
        candidates: output from hybrid_search or dense_search
        top_k:      number of diverse chunks to return
        lambda_:    balance relevance (1.0) vs diversity (0.0)
    """
    if not candidates:
        return []
    top_k = min(top_k, len(candidates))

    texts     = [c["text"] for c in candidates]
    q_emb     = np.array(encode_query(query))           # shape (384,)
    doc_embs  = np.array(encode_documents(texts))       # shape (N, 384)

    # Relevance of each candidate to query
    relevance = doc_embs @ q_emb                         # cosine sim (normalised)

    selected_idx = []
    remaining    = list(range(len(candidates)))

    while len(selected_idx) < top_k and remaining:
        if not selected_idx:
            # First pick: highest relevance
            best = max(remaining, key=lambda i: relevance[i])
        else:
            sel_embs = doc_embs[selected_idx]            # (S, 384)

            def mmr_score(i: int) -> float:
                rel   = float(relevance[i])
                # similarity to the most similar already-selected chunk
                sims  = doc_embs[i] @ sel_embs.T        # (S,)
                redun = float(np.max(sims))
                return lambda_ * rel - (1.0 - lambda_) * redun

            best = max(remaining, key=mmr_score)

        selected_idx.append(best)
        remaining.remove(best)

    return [candidates[i] for i in selected_idx]
