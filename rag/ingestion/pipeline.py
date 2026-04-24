"""
End-to-end ingestion pipeline:
  file → load → chunk → metadata → embed (dense + sparse) → upsert Pinecone
"""
from __future__ import annotations
import os
from typing import Any

from rag.ingestion.loaders import smart_load
from rag.ingestion.preprocessor import chunk_documents, add_metadata
from rag.embeddings.encoder import encode_documents


def ingest(
    file_path: str,
    metadata: dict[str, Any],
    namespace: str = "default",
    strategy: str = "auto",
    chunk_size: int = 512,
    chunk_overlap: int = 64,
) -> dict[str, Any]:
    """
    Full ingestion pipeline. Called from API endpoint and frontend uploader.

    metadata keys:
      doc_type    — required for namespace routing
      title       — human-readable document title
      source      — original URL or filename
      uploaded_by — user ID

    Returns a result dict with status, chunks count, and namespace.
    """
    from rag.retrieval.dense import get_pinecone_index
    from rag.retrieval.sparse import get_bm25_encoder

    # ── 1. Load ───────────────────────────────────────────────────────────────
    raw_docs = smart_load(file_path, strategy=strategy)
    if not raw_docs:
        return {"status": "error", "message": "No content could be extracted from the file."}

    # ── 2. Chunk + clean ──────────────────────────────────────────────────────
    chunks = chunk_documents(raw_docs, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    if not chunks:
        return {"status": "error", "message": "Document produced no usable chunks after splitting."}

    # ── 3. Add user metadata ──────────────────────────────────────────────────
    metadata.setdefault("file_name", os.path.basename(file_path))
    metadata.setdefault("file_path", file_path)
    chunks = add_metadata(chunks, metadata)

    # ── 4. Dense embeddings (all-MiniLM-L6-v2) ───────────────────────────────
    texts       = [c.page_content for c in chunks]
    dense_vecs  = encode_documents(texts)

    # ── 5. Sparse embeddings (BM25 via pinecone-text) ─────────────────────────
    bm25 = get_bm25_encoder()
    bm25.fit(texts)   # fit on this batch; for production use a pre-trained corpus
    sparse_vecs = bm25.encode_documents(texts)

    # ── 6. Build Pinecone vector records ──────────────────────────────────────
    vectors = []
    for chunk, dense, sparse in zip(chunks, dense_vecs, sparse_vecs):
        vectors.append({
            "id":            chunk.metadata["chunk_id"],
            "values":        dense,
            "sparse_values": sparse,
            "metadata": {
                **chunk.metadata,
                # Store first 1000 chars of text in metadata for retrieval display
                "text": chunk.page_content[:1000],
            },
        })

    # ── 7. Upsert to Pinecone in batches of 100 ───────────────────────────────
    index = get_pinecone_index()
    for i in range(0, len(vectors), 100):
        index.upsert(vectors=vectors[i:i + 100], namespace=namespace)

    return {
        "status":    "success",
        "chunks":    len(chunks),
        "namespace": namespace,
        "file":      metadata["file_name"],
        "doc_type":  metadata.get("doc_type", "general"),
    }
