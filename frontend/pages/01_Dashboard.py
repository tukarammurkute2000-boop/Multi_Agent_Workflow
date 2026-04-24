import streamlit as st
from utils.session import require_auth, setup_sidebar, get_client

st.set_page_config(page_title="Dashboard — Venture Pilot", page_icon="📊", layout="wide")
require_auth()
setup_sidebar()

st.title("📊 Dashboard")
st.caption("System-wide overview of your VC fund pipeline.")

client = get_client()

# ── API health ────────────────────────────────────────────────────────────────
health = client.health()
if "error" in health:
    st.error(f"⚠️ API server unreachable: {health['error']}")
    st.info("Start the backend with `python server.py` and refresh this page.")
    st.stop()

col_h1, col_h2 = st.columns([3, 1])
with col_h2:
    svc = health.get("services", {})
    with st.expander("Service Status"):
        st.markdown(f"- Anthropic: `{svc.get('anthropic', 'unknown')}`")
        st.markdown(f"- Supabase:  `{svc.get('supabase', 'unknown')}`")

# ── State metrics ─────────────────────────────────────────────────────────────
state = client.get_state()

if "error" in state:
    st.warning("Could not load system state.")
else:
    phase        = state.get("phase", "onboarding")
    demo_done    = state.get("demo_day_complete", False)

    PHASE_COLORS = {
        "onboarding":   "🟡",
        "foundation":   "🟡",
        "scouting":     "🔵",
        "pipeline":     "🟠",
        "post_demo_day":"🟢",
        "done":         "🟢",
    }
    badge = PHASE_COLORS.get(phase, "⚪")
    st.markdown(f"### {badge} Current phase: **{phase.replace('_', ' ').title()}**")
    st.divider()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Startups Found",   state.get("startups_count", 0))
    m2.metric("Scored",           state.get("scored_count", 0))
    m3.metric("In Pipeline",      state.get("pipeline_count", 0))
    m4.metric("Demo Day",         "✅ Done" if demo_done else "⏳ Pending")

    st.divider()

    # Fund config summary
    fund_cfg = state.get("fund_config", {})
    if fund_cfg:
        st.subheader("Fund Configuration")
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"**Name:** {fund_cfg.get('name', '—')}")
        c2.markdown(f"**Sectors:** {', '.join(fund_cfg.get('sectors', [])) or '—'}")
        c3.markdown(f"**Stages:** {', '.join(fund_cfg.get('stages', [])) or '—'}")
    else:
        st.info("No fund configuration set. Run the **Onboarding** agent to configure your fund.")

# ── Quick actions ─────────────────────────────────────────────────────────────
st.divider()
st.subheader("Quick Actions")
qa1, qa2, qa3 = st.columns(3)

with qa1:
    st.page_link("pages/04_Orchestration.py", label="▶ Run Full Pipeline",  icon="⚙️")
with qa2:
    st.page_link("pages/02_Scouting.py",       label="🔍 Scout Startups",    icon="🔍")
with qa3:
    st.page_link("pages/05_Reporting.py",      label="📄 Generate Reports",  icon="📄")
