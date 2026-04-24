import streamlit as st
from utils.session import require_auth, setup_sidebar, get_client

st.set_page_config(page_title="Scouting — Venture Pilot", page_icon="🔍", layout="wide")
require_auth()
setup_sidebar()

st.title("🔍 Scouting")
st.caption("Discover, score, and perform diligence on startups.")

client = get_client()

# ── Run sub-agent buttons ─────────────────────────────────────────────────────
st.subheader("Run Scouting Agents")
st.markdown("Each step feeds into the next. Run them in order or trigger the full scouting flow.")

col1, col2, col3, col4 = st.columns(4)

def _run(label: str, agent_path: str, payload: dict = None):
    with st.spinner(f"Running {label}…"):
        result = client.run_agent(agent_path, payload or {
            "fund_config": {}, "user_role": st.session_state.get("user_role", "fund_manager"),
            "startups": [], "scored_startups": [], "pipeline": [],
            "phase": "scouting", "demo_day_complete": False,
        })
    if "error" in result:
        st.error(result["error"])
    else:
        st.success(f"{label} completed.")
        st.json(result.get("data", result))

with col1:
    if st.button("1 · Web Scraping", use_container_width=True, help="Scrape startup databases via Apify"):
        _run("Web Scraping", "scouting/scrape")

with col2:
    if st.button("2 · Full Scouting Flow", use_container_width=True, type="primary",
                 help="Web scraping → AI discovery → Outreach → Diligence"):
        _run("Full Scouting", "scouting")

with col3:
    if st.button("3 · Score Startups", use_container_width=True,
                 help="AI scores startups against your fund thesis"):
        _run("Scoring", "scouting/score")

with col4:
    if st.button("4 · Tech Diligence", use_container_width=True,
                 help="GenAI generates and evaluates tech questions"):
        _run("Tech Diligence", "scouting/tech-diligence")

st.divider()

# ── Startups table ────────────────────────────────────────────────────────────
tab_all, tab_scored = st.tabs(["All Startups", "Scored Startups"])

with tab_all:
    startups = client.get_startups()
    if not startups:
        st.info("No startups found yet. Run Web Scraping or the Full Scouting Flow above.")
    else:
        st.metric("Total Startups", len(startups))
        st.dataframe(startups, use_container_width=True)

with tab_scored:
    scored = client.get_scored_startups()
    if not scored:
        st.info("No scored startups yet. Run the Scoring agent after scouting.")
    else:
        st.metric("Scored Startups", len(scored))
        st.dataframe(scored, use_container_width=True)
