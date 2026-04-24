import os
import tempfile
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

router = APIRouter(prefix="/api/v1/ingest", tags=["Knowledge Base"])

_ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".csv", ".xlsx", ".xls"}
_MAX_FILE_MB = 50


@router.post("", summary="Ingest a document into the Pinecone knowledge base")
async def ingest_document(
    file:       UploadFile = File(...),
    doc_type:   str = Form("general",   description="startup_profile | fund_thesis | market_report | mentor_profile | legal_doc | general"),
    namespace:  str = Form("default",   description="Pinecone namespace to store in"),
    title:      str = Form("",          description="Human-readable document title"),
    source:     str = Form("",          description="Original URL or source"),
    strategy:   str = Form("auto",      description="Loader strategy: auto | pypdf | pymupdf | pdfplumber | ocr | tabular"),
    chunk_size: int = Form(512,         description="Target chunk size in characters"),
):
    """
    Upload a file and run the full ingestion pipeline:
    load → chunk → embed (all-MiniLM-L6-v2) → upsert to Pinecone.

    Supported files: PDF, PNG, JPG, TIFF, CSV, XLSX.
    """
    from rag.ingestion.pipeline import ingest

    # Validate extension
    suffix = os.path.splitext(file.filename or "")[1].lower()
    if suffix not in _ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{suffix}'. Allowed: {_ALLOWED_EXTENSIONS}",
        )

    # Validate size
    content = await file.read()
    size_mb  = len(content) / (1024 * 1024)
    if size_mb > _MAX_FILE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_mb:.1f} MB). Max allowed: {_MAX_FILE_MB} MB.",
        )

    # Write to temp file and ingest
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        metadata = {
            "doc_type":  doc_type,
            "title":     title or file.filename,
            "source":    source or file.filename,
            "namespace": namespace,
        }
        result = ingest(
            tmp_path,
            metadata=metadata,
            namespace=namespace,
            strategy=strategy,
            chunk_size=chunk_size,
        )
    finally:
        os.unlink(tmp_path)

    if result.get("status") == "error":
        raise HTTPException(status_code=422, detail=result["message"])

    return result


@router.get("/namespaces", summary="List all Pinecone namespaces with doc counts")
async def list_namespaces():
    try:
        from rag.retrieval.dense import get_pinecone_index
        stats = get_pinecone_index().describe_index_stats()
        return {
            "index":      stats.index_fullness,
            "namespaces": {
                ns: {"vector_count": info.vector_count}
                for ns, info in stats.namespaces.items()
            },
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/search", summary="Search the knowledge base (for testing retrieval)")
async def search_knowledge_base(
    query:     str = Form(...),
    namespace: str = Form("default"),
    top_k:     int = Form(5),
    mode:      str = Form("hybrid", description="hybrid | dense | sparse"),
):
    try:
        if mode == "hybrid":
            from rag.retrieval.hybrid import hybrid_search
            results = hybrid_search(query, top_k=top_k, namespace=namespace)
        elif mode == "dense":
            from rag.embeddings.encoder import encode_query
            from rag.retrieval.dense import dense_search
            results = dense_search(encode_query(query), top_k=top_k, namespace=namespace)
        else:
            from rag.retrieval.sparse import sparse_search
            results = sparse_search(query, top_k=top_k, namespace=namespace)

        return {"query": query, "mode": mode, "results": results}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
