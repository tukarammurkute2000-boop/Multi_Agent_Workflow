"""
Text preprocessing: clean → chunk → add metadata → generate stable chunk IDs.
"""
from __future__ import annotations
import hashlib
import re
from typing import Any

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ── Text cleaning ─────────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)           # collapse 3+ blank lines
    text = re.sub(r'[ \t]{2,}', ' ', text)           # collapse multiple spaces
    text = re.sub(r'[^\x00-\x7F\n]', ' ', text)      # strip non-ASCII except newlines
    text = re.sub(r'\s+\.', '.', text)                # fix spaced punctuation
    return text.strip()


# ── Chunking ──────────────────────────────────────────────────────────────────

def chunk_documents(
    docs: list[Document],
    chunk_size: int = 512,
    chunk_overlap: int = 64,
) -> list[Document]:
    """
    Split documents into overlapping chunks using recursive character splitting.
    Cleans text before splitting.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
        length_function=len,
    )

    chunks: list[Document] = []
    for doc in docs:
        doc.page_content = clean_text(doc.page_content)
        if not doc.page_content:
            continue
        split = splitter.split_documents([doc])
        total = len(split)
        for idx, chunk in enumerate(split):
            chunk.metadata["chunk_index"] = idx
            chunk.metadata["chunk_total"] = total
            chunks.append(chunk)

    return chunks


# ── Metadata ──────────────────────────────────────────────────────────────────

def add_metadata(
    docs: list[Document],
    extra: dict[str, Any],
) -> list[Document]:
    """
    Attach user-supplied metadata to every chunk.
    Also generates a stable chunk_id for Pinecone upsert deduplication.

    extra keys (all optional but recommended):
      doc_type    — "startup_profile" | "fund_thesis" | "market_report" |
                    "legal_doc" | "mentor_profile" | "general"
      title       — document title
      source      — original source URL or file path
      uploaded_by — user ID who uploaded this
      namespace   — Pinecone namespace target
      date        — document date (ISO string)
    """
    doc_type = extra.get("doc_type", "general")

    for doc in docs:
        doc.metadata.update(extra)

        # Stable ID: hash of (doc_type + source + page + chunk_index)
        raw_id = (
            f"{doc_type}"
            f"_{doc.metadata.get('source', '')}"
            f"_p{doc.metadata.get('page', 0)}"
            f"_c{doc.metadata.get('chunk_index', 0)}"
        )
        doc.metadata["chunk_id"] = hashlib.md5(raw_id.encode()).hexdigest()

        # Pinecone metadata values must be str/int/float/bool/list[str]
        # Coerce anything else to string
        cleaned_meta = {}
        for k, v in doc.metadata.items():
            if isinstance(v, (str, int, float, bool)):
                cleaned_meta[k] = v
            elif isinstance(v, list):
                cleaned_meta[k] = [str(i) for i in v]
            else:
                cleaned_meta[k] = str(v)
        doc.metadata = cleaned_meta

    return docs
