import streamlit as st
from utils.auth import sign_in, sign_up, is_demo_mode

st.set_page_config(
    page_title="Venture Pilot — Sign In",
    page_icon="🚀",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    /* hide default sidebar nav when not logged in */
    [data-testid="stSidebarNav"] { display: none; }

    /* center the main card */
    .block-container { max-width: 480px; padding-top: 4rem; }

    /* full-width buttons */
    .stButton > button { width: 100%; }

    /* brand header */
    .brand { text-align: center; margin-bottom: 1.5rem; }
    .brand h1 { font-size: 2.4rem; margin-bottom: 0; }
    .brand p  { color: #888; font-size: 0.95rem; margin-top: 0.2rem; }
</style>
""", unsafe_allow_html=True)

# ── Already logged in ────────────────────────────────────────────────────────
if st.session_state.get("authenticated"):
    st.success(f"Already signed in as **{st.session_state.get('user_email')}**")
    st.page_link("pages/01_Dashboard.py", label="Go to Dashboard →", icon="📊")
    st.stop()

# ── Branding ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="brand">
    <h1>🚀 Venture Pilot</h1>
    <p>Multi-Agent AI System for VC Fund Management</p>
</div>
""", unsafe_allow_html=True)

if is_demo_mode():
    st.info("**Demo mode** — Supabase is not configured. Any email/password will work.", icon="ℹ️")

# ── Auth tabs ─────────────────────────────────────────────────────────────────
tab_login, tab_signup = st.tabs(["Sign In", "Create Account"])

# ── Sign In ───────────────────────────────────────────────────────────────────
with tab_login:
    with st.form("login_form", clear_on_submit=False):
        email    = st.text_input("Email address", placeholder="you@venturepilot.ai")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        st.markdown("")
        submitted = st.form_submit_button("Sign In", use_container_width=True, type="primary")

    if submitted:
        if not email or not password:
            st.error("Please enter your email and password.")
        else:
            with st.spinner("Signing in…"):
                result = sign_in(email, password)
            if result.get("success"):
                st.session_state.authenticated  = True
                st.session_state.user_email     = email
                st.session_state.user_id        = result.get("user_id", "")
                st.session_state.access_token   = result.get("access_token", "")
                st.session_state.user_role      = "fund_manager"
                st.rerun()
            else:
                st.error(result.get("error", "Sign-in failed. Please check your credentials."))

# ── Create Account ────────────────────────────────────────────────────────────
with tab_signup:
    with st.form("signup_form", clear_on_submit=True):
        new_name     = st.text_input("Full name", placeholder="Jane Smith")
        new_email    = st.text_input("Email address", placeholder="you@venturepilot.ai", key="su_email")
        new_role     = st.selectbox(
            "Your role",
            options=["fund_manager", "partner", "analyst", "associate"],
            format_func=lambda r: r.replace("_", " ").title(),
        )
        new_password = st.text_input("Password", type="password",
                                     placeholder="Min. 6 characters", key="su_pass")
        confirm_pw   = st.text_input("Confirm password", type="password",
                                     placeholder="Repeat password", key="su_confirm")
        st.markdown("")
        submitted_su = st.form_submit_button("Create Account", use_container_width=True, type="primary")

    if submitted_su:
        if not new_email or not new_password:
            st.error("Email and password are required.")
        elif new_password != confirm_pw:
            st.error("Passwords do not match.")
        elif len(new_password) < 6:
            st.error("Password must be at least 6 characters.")
        else:
            with st.spinner("Creating your account…"):
                result = sign_up(new_email, new_password, new_name, new_role)
            if result.get("success"):
                st.success(result.get("message", "Account created! You can now sign in."))
                if is_demo_mode():
                    st.session_state.authenticated = True
                    st.session_state.user_email    = new_email
                    st.session_state.user_id       = "demo-user"
                    st.session_state.access_token  = "demo-token"
                    st.session_state.user_role     = new_role
                    st.rerun()
            else:
                st.error(result.get("error", "Account creation failed. Please try again."))
