import time
import streamlit as st
from utils.session import require_auth, setup_sidebar, get_client

st.set_page_config(page_title="Orchestration — Venture Pilot", page_icon="⚙️", layout="wide")
require_auth()
setup_sidebar()

st.title("⚙️ Orchestration")
st.caption("Trigger and monitor the full 4-phase LangGraph pipeline.")

client = get_client()

# ── Flow diagram ──────────────────────────────────────────────────────────────
with st.expander("View Flow Architecture"):
    st.markdown("""
```
START
  ├─⇉ Onboarding       (Phase 1 · parallel)
  └─⇉ Social Media     (Phase 1 · parallel)
        ↓ fan-in
      Web Scraping      (Phase 2 · sequential)
        ↓
      AI Discovery      (Phase 2 · sequential)
        ↓
      Mail Outreach     (Phase 2 · sequential)
        ↓ ◇ IF applications received
        ├─YES→ Scoring → Tech Diligence → Business Diligence
        └─NO──────────────────────────────────────────┐
                                                      ↓
                                              Phase 3 Start
                                    ├─⇉ Pipeline   (parallel)
                                    ├─⇉ Mentoring  (parallel)
                                    └─⇉ Reporting  (parallel · always-on)
                                              ↓ fan-in
                                          Phase 3 Sync
                                              ↓ ◇ IF demo day complete
                                    ├─YES→ Phase 4 Start
                                    │       ├─⇉ Portfolio  (parallel)
                                    │       └─⇉ Investor   (parallel)
                                    └─NO→ END
```
""")

st.divider()

# ── Start a new run ───────────────────────────────────────────────────────────
st.subheader("Start a New Run")

with st.form("run_form"):
    cols = st.columns([2, 1, 1])
    fund_name  = cols[0].text_input("Fund Name", placeholder="Venture Pilot Fund I")
    user_role  = cols[1].selectbox("Your Role",
                                   ["fund_manager", "partner", "analyst", "associate"],
                                   format_func=lambda r: r.replace("_", " ").title())
    demo_done  = cols[2].checkbox("Demo Day Complete", value=False)

    sector_input = st.text_input("Target Sectors (comma-separated)",
                                 placeholder="SaaS, FinTech, HealthTech")
    stage_input  = st.text_input("Target Stages (comma-separated)",
                                 placeholder="Pre-Seed, Seed, Series A")

    launched = st.form_submit_button("▶ Launch Full Pipeline", type="primary", use_container_width=True)

if launched:
    fund_config = {
        "name":     fund_name,
        "sectors":  [s.strip() for s in sector_input.split(",") if s.strip()],
        "stages":   [s.strip() for s in stage_input.split(",")  if s.strip()],
        "thesis":   {},
    }
    result = client.start_run(fund_config, user_role, demo_done)
    if "error" in result:
        st.error(result["error"])
    else:
        run_id = result.get("run_id", "")
        st.success(f"Run started! **run_id:** `{run_id}`")
        st.session_state["last_run_id"] = run_id

st.divider()

# ── Poll a specific run ───────────────────────────────────────────────────────
st.subheader("Check Run Status")

default_id = st.session_state.get("last_run_id", "")
run_id_input = st.text_input("Run ID", value=default_id, placeholder="Paste a run_id here")

col_check, col_refresh = st.columns([1, 1])

if col_check.button("Check Status", use_container_width=True) and run_id_input:
    status = client.get_run(run_id_input)
    if "error" in status:
        st.error(status["error"])
    else:
        _s = status.get("status", "unknown")
        color = {"pending": "🟡", "running": "🔵", "completed": "🟢", "failed": "🔴"}.get(_s, "⚪")
        st.markdown(f"{color} **Status:** {_s.upper()}  |  **Phase:** {status.get('phase', '—')}")
        if status.get("result"):
            st.json(status["result"])
        if status.get("error"):
            st.error(f"Error: {status['error']}")

st.divider()

# ── Run history ───────────────────────────────────────────────────────────────
st.subheader("Run History")

if st.button("Refresh", use_container_width=False):
    st.rerun()

runs = client.list_runs()
if not runs:
    st.info("No runs yet. Start a pipeline above.")
else:
    STATUS_ICON = {"pending": "🟡", "running": "🔵", "completed": "🟢", "failed": "🔴"}
    for run in reversed(runs):
        rid  = run.get("run_id", "")
        stat = run.get("status", "unknown")
        icon = STATUS_ICON.get(stat, "⚪")
        with st.expander(f"{icon} `{rid[:16]}…`  —  {stat.upper()}  |  phase: {run.get('phase', '—')}"):
            if run.get("result"):
                st.json(run["result"])
            if run.get("error"):
                st.error(run["error"])
            if stat in ("completed", "failed"):
                if st.button("Delete", key=f"del_{rid}"):
                    if client.delete_run(rid):
                        st.rerun()
