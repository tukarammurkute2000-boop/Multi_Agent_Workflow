import streamlit as st
from utils.session import require_auth, setup_sidebar, get_client

st.set_page_config(page_title="Reporting — Venture Pilot", page_icon="📄", layout="wide")
require_auth()
setup_sidebar()

st.title("📄 Reporting")
st.caption("Generate platform, investor, and fund manager reports.")

client = get_client()

st.info("The Reporting Agent is an **always-on background agent** in Phase 3. "
        "It can also be triggered individually here at any time.", icon="ℹ️")

st.divider()

# ── Report triggers ───────────────────────────────────────────────────────────
st.subheader("Generate Reports")

col1, col2, col3 = st.columns(3)

base_payload = {
    "fund_config": {}, "user_role": st.session_state.get("user_role", "fund_manager"),
    "startups": [], "scored_startups": [], "pipeline": [],
    "phase": "pipeline", "demo_day_complete": False,
}

with col1:
    st.markdown("**Platform Report**")
    st.caption("Full platform-wide activity summary.")
    if st.button("Generate Platform Report", use_container_width=True, type="primary"):
        with st.spinner("Generating…"):
            r = client.run_agent("reporting", base_payload)
        st.success("Report generated.") if "error" not in r else st.error(r["error"])

with col2:
    st.markdown("**Investor Report**")
    st.caption("Deal flow and portfolio update for LPs.")
    if st.button("Generate Investor Report", use_container_width=True):
        with st.spinner("Generating…"):
            r = client.run_agent("reporting", base_payload)
        st.success("Report generated.") if "error" not in r else st.error(r["error"])

with col3:
    st.markdown("**Fund Manager Dashboard**")
    st.caption("Internal metrics and pipeline health.")
    if st.button("Generate FM Report", use_container_width=True):
        with st.spinner("Generating…"):
            r = client.run_agent("reporting", base_payload)
        st.success("Report generated.") if "error" not in r else st.error(r["error"])

st.divider()

# ── Post Demo Day reports ─────────────────────────────────────────────────────
st.subheader("Post Demo Day Reports")

state     = client.get_state()
demo_done = state.get("demo_day_complete", False) if "error" not in state else False

if not demo_done:
    st.warning("Post Demo Day reports are only available after Demo Day is complete.")
else:
    c4, c5 = st.columns(2)

    with c4:
        st.markdown("**LP Annual Report**")
        st.caption("Auto-generated LP report via Investor Agent.")
        if st.button("Generate LP Report", use_container_width=True, type="primary"):
            with st.spinner("Generating…"):
                r = client.run_agent("investor", {**base_payload, "phase": "post_demo_day", "demo_day_complete": True})
            st.success("LP Report generated.") if "error" not in r else st.error(r["error"])

    with c5:
        st.markdown("**Portfolio Update**")
        st.caption("Monthly/quarterly PortCo updates via Portfolio Agent.")
        if st.button("Generate Portfolio Update", use_container_width=True):
            with st.spinner("Generating…"):
                r = client.run_agent("portfolio", {**base_payload, "phase": "post_demo_day", "demo_day_complete": True})
            st.success("Portfolio update generated.") if "error" not in r else st.error(r["error"])
