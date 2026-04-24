"""
Multi-strategy document loader.
Priority order for PDFs (auto mode):
  1. PyMuPDF  — fast, handles most PDFs
  2. pdfplumber — better for tables
  3. PyPDF    — pure-python fallback
  4. OCR      — last resort for scanned/image PDFs

Tabular files (.csv, .xlsx) are handled separately via pandas.
Images (.png, .jpg, etc.) go straight to OCR.
"""
from __future__ import annotations
import os
from pathlib import Path

from langchain_core.documents import Document


# ── Individual loaders ────────────────────────────────────────────────────────

def load_with_pypdf(path: str) -> list[Document]:
    from pypdf import PdfReader
    reader = PdfReader(path)
    docs = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text.strip():
            docs.append(Document(
                page_content=text,
                metadata={"source": path, "page": i + 1, "loader": "pypdf"},
            ))
    return docs


def load_with_pymupdf(path: str) -> list[Document]:
    import fitz
    pdf = fitz.open(path)
    docs = []
    for i, page in enumerate(pdf):
        text = page.get_text("text")
        if text.strip():
            docs.append(Document(
                page_content=text,
                metadata={"source": path, "page": i + 1, "loader": "pymupdf"},
            ))
    pdf.close()
    return docs


def load_with_pdfplumber(path: str) -> list[Document]:
    """Extracts body text AND tables (tables rendered as tab-separated rows)."""
    import pdfplumber
    docs = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            for table in (page.extract_tables() or []):
                rows = [
                    "\t".join(str(c) if c else "" for c in row)
                    for row in table if row
                ]
                text += "\n[TABLE]\n" + "\n".join(rows) + "\n[/TABLE]\n"
            if text.strip():
                docs.append(Document(
                    page_content=text,
                    metadata={"source": path, "page": i + 1, "loader": "pdfplumber",
                              "has_tables": bool(page.extract_tables())},
                ))
    return docs


def load_with_ocr(path: str) -> list[Document]:
    """OCR via pytesseract — for scanned PDFs and image files."""
    import pytesseract
    from PIL import Image
    import fitz

    suffix = Path(path).suffix.lower()
    docs   = []

    if suffix in (".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"):
        img  = Image.open(path)
        text = pytesseract.image_to_string(img)
        if text.strip():
            docs.append(Document(
                page_content=text,
                metadata={"source": path, "page": 1, "loader": "ocr"},
            ))

    elif suffix == ".pdf":
        pdf = fitz.open(path)
        for i, page in enumerate(pdf):
            pix = page.get_pixmap(dpi=200)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(img)
            if text.strip():
                docs.append(Document(
                    page_content=text,
                    metadata={"source": path, "page": i + 1, "loader": "ocr"},
                ))
        pdf.close()

    return docs


def load_tabular(path: str) -> list[Document]:
    """
    CSV / Excel: each row becomes one Document chunk.
    A summary row is prepended with column names for context.
    """
    import pandas as pd

    suffix = Path(path).suffix.lower()
    df = pd.read_csv(path) if suffix == ".csv" else pd.read_excel(path)

    docs = []
    # Schema row — helps retrieval understand the columns
    cols_summary = "Columns: " + ", ".join(df.columns.tolist())
    docs.append(Document(
        page_content=cols_summary,
        metadata={"source": path, "row": -1, "loader": "tabular", "type": "schema"},
    ))

    for i, row in df.iterrows():
        parts = [f"{col}: {val}" for col, val in row.items() if not pd.isna(val)]
        text  = " | ".join(parts)
        if text.strip():
            docs.append(Document(
                page_content=text,
                metadata={"source": path, "row": int(i),
                          "loader": "tabular", "columns": list(df.columns)},
            ))
    return docs


# ── Smart auto-loader ─────────────────────────────────────────────────────────

_LOADER_MAP = {
    "pypdf":      load_with_pypdf,
    "pymupdf":    load_with_pymupdf,
    "pdfplumber": load_with_pdfplumber,
    "ocr":        load_with_ocr,
    "tabular":    load_tabular,
}

_CONTENT_THRESHOLD = 80   # minimum chars per page to consider extraction successful


def _has_content(docs: list[Document]) -> bool:
    return bool(docs) and any(len(d.page_content.strip()) >= _CONTENT_THRESHOLD for d in docs)


def smart_load(path: str, strategy: str = "auto") -> list[Document]:
    """
    Load a file using the most appropriate strategy.

    strategy options:
      "auto"       — auto-detect (recommended)
      "pypdf"      — force PyPDF
      "pymupdf"    — force PyMuPDF
      "pdfplumber" — force pdfplumber (best for tables)
      "ocr"        — force OCR (best for scanned docs)
      "tabular"    — force tabular (CSV / Excel)
    """
    if strategy != "auto":
        loader = _LOADER_MAP.get(strategy)
        if not loader:
            raise ValueError(f"Unknown strategy: {strategy}")
        return loader(path)

    suffix = Path(path).suffix.lower()

    # Tabular
    if suffix in (".csv", ".xlsx", ".xls"):
        return load_tabular(path)

    # Images → OCR immediately
    if suffix in (".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"):
        return load_with_ocr(path)

    if suffix == ".pdf":
        # Try PyMuPDF first (fastest)
        docs = load_with_pymupdf(path)
        if _has_content(docs):
            return docs

        # Try pdfplumber (better table extraction)
        docs = load_with_pdfplumber(path)
        if _has_content(docs):
            return docs

        # Try PyPDF (pure-python)
        docs = load_with_pypdf(path)
        if _has_content(docs):
            return docs

        # Last resort: OCR (scanned PDF)
        return load_with_ocr(path)

    return []
