import streamlit as st
from utils.session import require_auth, setup_sidebar, get_client

st.set_page_config(page_title="Pipeline — Venture Pilot", page_icon="🔄", layout="wide")
require_auth()
setup_sidebar()

st.title("🔄 Pipeline")
st.caption("Manage active deals and trigger Phase 3 agents.")

client = get_client()
state  = client.get_state()

# ── Phase 3 agent controls ────────────────────────────────────────────────────
st.subheader("Phase 3 Agents")
st.markdown("Pipeline, Mentoring, and Reporting run in **parallel** in the full orchestration. "
            "You can also trigger each individually here.")

c1, c2, c3 = st.columns(3)

def _run_agent(label: str, path: str):
    with st.spinner(f"Running {label}…"):
        r = client.run_agent(path, {
            "fund_config": state.get("fund_config", {}),
            "user_role": st.session_state.get("user_role", "fund_manager"),
            "startups": [], "scored_startups": [], "pipeline": [],
            "phase": "pipeline", "demo_day_complete": False,
        })
    if "error" in r:
        st.error(r["error"])
    else:
        st.success(f"{label} completed.")

with c1:
    st.markdown("**Pipeline Agent**")
    st.caption("Deal management, scheduling, scoring updates, mentoring needs.")
    if st.button("Run Pipeline Agent", use_container_width=True, type="primary"):
        _run_agent("Pipeline", "pipeline")

with c2:
    st.markdown("**Mentoring / Program Agent**")
    st.caption("Mentor matching, investor intros, Demo Day logistics, compliance.")
    if st.button("Run Mentoring Agent", use_container_width=True):
        _run_agent("Mentoring", "mentoring")

with c3:
    st.markdown("**Reporting Agent** _(always-on)_")
    st.caption("Platform reports, investor reports, fund manager dashboards.")
    if st.button("Run Reporting Agent", use_container_width=True):
        _run_agent("Reporting", "reporting")

st.divider()

# ── Pipeline table ────────────────────────────────────────────────────────────
st.subheader("Active Pipeline")
pipeline = client.get_pipeline()

if not pipeline:
    st.info("No deals in the pipeline yet. Run the Pipeline Agent or start a full orchestration run.")
else:
    st.metric("Deals in Pipeline", len(pipeline))
    st.dataframe(pipeline, use_container_width=True)

st.divider()

# ── Demo Day ──────────────────────────────────────────────────────────────────
st.subheader("Demo Day")
demo_done = state.get("demo_day_complete", False) if "error" not in state else False

if demo_done:
    st.success("✅ Demo Day is complete. Phase 4 agents (Portfolio + Investor) are active.")
    col_p, col_i = st.columns(2)
    with col_p:
        if st.button("Run Portfolio Agent", use_container_width=True, type="primary"):
            with st.spinner("Running Portfolio Agent…"):
                r = client.run_agent("portfolio", {
                    "fund_config": {}, "user_role": st.session_state.get("user_role", "fund_manager"),
                    "startups": [], "scored_startups": [], "pipeline": [],
                    "phase": "post_demo_day", "demo_day_complete": True,
                })
            st.success("Portfolio agent completed.") if "error" not in r else st.error(r["error"])
    with col_i:
        if st.button("Run Investor Agent", use_container_width=True):
            with st.spinner("Running Investor Agent…"):
                r = client.run_agent("investor", {
                    "fund_config": {}, "user_role": st.session_state.get("user_role", "fund_manager"),
                    "startups": [], "scored_startups": [], "pipeline": [],
                    "phase": "post_demo_day", "demo_day_complete": True,
                })
            st.success("Investor agent completed.") if "error" not in r else st.error(r["error"])
else:
    st.info("⏳ Demo Day has not been completed yet. The Mentoring Agent will set this when Demo Day runs.")
