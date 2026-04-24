"""
Knowledge Base — document ingestion into Pinecone.
Supports: PDF (text + tables + OCR), CSV, Excel, images.
After upload, runs full pipeline: load → chunk → embed → upsert.
"""
import streamlit as st
import httpx
from utils.session import require_auth, setup_sidebar

st.set_page_config(page_title="Knowledge Base — Venture Pilot", page_icon="🗄️", layout="wide")
require_auth()
setup_sidebar()

st.title("🗄️ Knowledge Base")
st.caption("Ingest documents into Pinecone. All agents retrieve from this knowledge base.")

BASE_URL = "http://localhost:8000"

# ── Namespace guide ───────────────────────────────────────────────────────────
with st.expander("Namespace guide — where to store each doc type"):
    st.markdown("""
| Namespace | Doc types to store here |
|---|---|
| `startup_profiles` | Pitch decks, startup one-pagers, application forms |
| `mentor_profiles` | Mentor bios, LinkedIn exports, expertise descriptions |
| `fund_data` | Fund thesis, LP agreements, historical deal notes, reports |
| `market_reports` | Industry reports, competitor landscapes, market sizing |
| `legal_docs` | Term sheets, contracts, compliance documents |
| `default` | General / uncategorised documents |

**Which agent uses which namespace:**
- **AI Discovery** → `startup_profiles`
- **Scoring** → `fund_data`
- **Tech/Business Diligence** → `market_reports`
- **Mentor Match (MMR)** → `mentor_profiles`
- **Pipeline / Portfolio / Investor (Adaptive RAG)** → `fund_data`
- **Reporting (Autonomous RAG)** → `fund_data`
""")

st.divider()

# ── Upload form ───────────────────────────────────────────────────────────────
st.subheader("Upload Document")

col_form, col_meta = st.columns([3, 2])

with col_form:
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "png", "jpg", "jpeg", "tiff", "csv", "xlsx", "xls"],
        help="PDF (text, tables, scanned), images (OCR), CSV, Excel",
    )

with col_meta:
    doc_type  = st.selectbox("Document type", [
        "startup_profile", "fund_thesis", "market_report",
        "mentor_profile", "legal_doc", "general",
    ])
    namespace = st.selectbox("Pinecone namespace", [
        "startup_profiles", "mentor_profiles", "fund_data",
        "market_reports", "legal_docs", "default",
    ])
    title  = st.text_input("Title (optional)", placeholder="Q1 2026 Market Report")
    source = st.text_input("Source URL (optional)", placeholder="https://...")
    strategy = st.selectbox("Loader strategy", [
        "auto", "pymupdf", "pdfplumber", "pypdf", "ocr", "tabular",
    ], help="'auto' selects the best loader automatically")
    chunk_size = st.slider("Chunk size (chars)", 256, 1024, 512, 64)

st.markdown("")
ingest_btn = st.button("⬆ Ingest Document", type="primary",
                       disabled=uploaded_file is None, use_container_width=False)

if ingest_btn and uploaded_file:
    with st.spinner(f"Ingesting '{uploaded_file.name}'…"):
        try:
            resp = httpx.post(
                f"{BASE_URL}/api/v1/ingest",
                data={
                    "doc_type":   doc_type,
                    "namespace":  namespace,
                    "title":      title,
                    "source":     source,
                    "strategy":   strategy,
                    "chunk_size": str(chunk_size),
                },
                files={"file": (uploaded_file.name, uploaded_file.getvalue(),
                                uploaded_file.type or "application/octet-stream")},
                timeout=120.0,
            )
            if resp.status_code == 200:
                r = resp.json()
                st.success(
                    f"✅ Ingested **{r['file']}** — "
                    f"{r['chunks']} chunks → namespace `{r['namespace']}`"
                )
            else:
                st.error(f"Ingestion failed ({resp.status_code}): {resp.text}")
        except httpx.ConnectError:
            st.error("API server is not running. Start it with `python server.py`.")
        except Exception as exc:
            st.error(f"Error: {exc}")

st.divider()

# ── Namespace stats ───────────────────────────────────────────────────────────
st.subheader("Pinecone Index Stats")

col_ns, col_search = st.columns([1, 1])

with col_ns:
    if st.button("Refresh Stats", use_container_width=True):
        try:
            r = httpx.get(f"{BASE_URL}/api/v1/ingest/namespaces", timeout=15)
            if r.status_code == 200:
                data = r.json()
                st.metric("Index fullness", f"{data.get('index', 0):.1%}")
                ns_data = data.get("namespaces", {})
                if ns_data:
                    for ns_name, info in ns_data.items():
                        st.markdown(f"- `{ns_name}`: **{info['vector_count']:,}** vectors")
                else:
                    st.info("No documents ingested yet.")
            else:
                st.error(f"Could not load stats: {r.text}")
        except Exception as exc:
            st.error(str(exc))

# ── Test retrieval ────────────────────────────────────────────────────────────
with col_search:
    st.markdown("**Test Retrieval**")
    test_query = st.text_input("Search query", placeholder="B2B SaaS startup Series A")
    test_ns    = st.selectbox("Namespace to search", [
        "startup_profiles", "mentor_profiles", "fund_data",
        "market_reports", "legal_docs", "default",
    ], key="search_ns")
    test_mode  = st.radio("Mode", ["hybrid", "dense", "sparse"], horizontal=True)
    test_k     = st.number_input("Top K", 1, 20, 5)

    if st.button("Search", use_container_width=True) and test_query:
        with st.spinner("Searching…"):
            try:
                resp = httpx.post(
                    f"{BASE_URL}/api/v1/ingest/search",
                    data={
                        "query":     test_query,
                        "namespace": test_ns,
                        "top_k":     str(test_k),
                        "mode":      test_mode,
                    },
                    timeout=30,
                )
                if resp.status_code == 200:
                    results = resp.json().get("results", [])
                    if not results:
                        st.info("No results found.")
                    for i, r in enumerate(results, 1):
                        with st.expander(f"#{i}  score={r.get('score', 0):.4f}  —  {r.get('metadata', {}).get('title', 'untitled')}"):
                            st.write(r["text"])
                            st.json(r.get("metadata", {}))
                else:
                    st.error(resp.text)
            except Exception as exc:
                st.error(str(exc))
