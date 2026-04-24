"""
Single embedding model for the entire system.
Model: all-MiniLM-L6-v2  (384-dim, fast, good quality)
Same model used for BOTH document ingestion and query encoding — critical for
retrieval consistency.
"""
from __future__ import annotations
from sentence_transformers import SentenceTransformer
import numpy as np

_MODEL_NAME = "all-MiniLM-L6-v2"
_model: SentenceTransformer | None = None


def get_encoder() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(_MODEL_NAME)
    return _model


def encode(texts: list[str] | str, batch_size: int = 64) -> np.ndarray:
    if isinstance(texts, str):
        texts = [texts]
    return get_encoder().encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,   # cosine sim = dot product when normalised
        show_progress_bar=False,
    )


def encode_query(query: str) -> list[float]:
    """Encode a single user query → flat float list for Pinecone."""
    return encode(query)[0].tolist()


def encode_documents(texts: list[str]) -> list[list[float]]:
    """Encode a batch of document chunks → list of float lists."""
    return encode(texts).tolist()
