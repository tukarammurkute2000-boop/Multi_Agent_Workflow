import streamlit as st
from utils.auth import sign_out


def require_auth() -> None:
    """Call at the top of every protected page. Stops rendering if not logged in."""
    if not st.session_state.get("authenticated"):
        st.warning("You must be signed in to view this page.")
        st.page_link("app.py", label="Go to Sign In", icon="🔐")
        st.stop()


def setup_sidebar() -> None:
    """Renders the persistent sidebar with user info and nav links."""
    with st.sidebar:
        st.markdown("## 🚀 Venture Pilot")
        st.caption("Multi-Agent AI System")
        st.divider()

        st.markdown(f"**{st.session_state.get('user_email', '')}**")
        role = st.session_state.get("user_role", "fund_manager")
        st.caption(f"Role: {role.replace('_', ' ').title()}")
        st.divider()

        st.page_link("pages/01_Dashboard.py",     label="Dashboard",      icon="📊")
        st.page_link("pages/02_Scouting.py",       label="Scouting",       icon="🔍")
        st.page_link("pages/03_Pipeline.py",       label="Pipeline",       icon="🔄")
        st.page_link("pages/04_Orchestration.py",  label="Orchestration",  icon="⚙️")
        st.page_link("pages/05_Reporting.py",      label="Reporting",      icon="📄")
        st.page_link("pages/06_Knowledge_Base.py", label="Knowledge Base",  icon="🗄️")

        st.divider()
        if st.button("Sign Out", use_container_width=True, type="secondary"):
            sign_out(st.session_state.get("access_token", ""))
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


def get_client():
    """Returns an API client pre-loaded with the current session token."""
    from utils.api_client import VenturePilotClient
    return VenturePilotClient(token=st.session_state.get("access_token", ""))
