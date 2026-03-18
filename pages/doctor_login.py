import streamlit as st

# ── Hardcoded credentials (replace with Supabase auth in v2) ──────────────────
DOCTOR_CREDENTIALS = {
    "doctor":  "doc123",
    "drsmith": "smith456",
    "drjones": "jones789"
}

def render():
    # ── Session State ──────────────────────────────────────────────────────
    if "doctor_logged_in" not in st.session_state:
        st.session_state.doctor_logged_in = False
    if "doctor_username" not in st.session_state:
        st.session_state.doctor_username = ""

    # ── If already logged in, go straight to terminal ─────────────────────
    if st.session_state.doctor_logged_in:
        from pages import doctor_terminal
        doctor_terminal.render()
        return

    # ── Login UI ───────────────────────────────────────────────────────────
    _render_login_screen()


def _render_login_screen():
    # Navbar
    st.markdown("""
    <div style="display:flex; align-items:center; justify-content:space-between;
                padding:14px 0; margin-bottom:8px;
                border-bottom:2px solid #E8EDF2;">
        <div>
            <div style="font-family:'Poppins',sans-serif; font-size:20px;
                        font-weight:800; color:#1A73E8;">
                🏥 SIMPLIFICANT
            </div>
            <div style="font-size:11px; color:#8A9BB0;">
                Emergency Response Network
            </div>
        </div>
        <div style="font-size:12px; color:#8A9BB0;">
            Doctor Portal
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Centered login card
    _, center_col, _ = st.columns([1, 1.4, 1])

    with center_col:
        st.markdown("""
        <div style="background:#FFFFFF; border-radius:24px; padding:44px 40px;
                    box-shadow:0 12px 48px rgba(26,115,232,0.12);
                    border:1px solid #E8EDF2;">

            <!-- Icon + Title -->
            <div style="text-align:center; margin-bottom:32px;">
                <div style="width:72px; height:72px; border-radius:50%;
                            background:linear-gradient(135deg,#1A73E8,#0D47A1);
                            display:flex; align-items:center; justify-content:center;
                            font-size:32px; margin:0 auto 16px;">
                    👨‍⚕️
                </div>
                <div style="font-family:'Poppins',sans-serif; font-size:24px;
                            font-weight:700; color:#1A2332;">
                    Doctor Login
                </div>
                <div style="font-size:13px; color:#8A9BB0; margin-top:6px;">
                    Access your triage terminal and patient queue
                </div>
            </div>

        </div>
        """, unsafe_allow_html=True)

        # Login form
        with st.form("doctor_login_form", clear_on_submit=False):
            username = st.text_input(
                "👤 Username",
                placeholder="Enter your username",
            )
            password = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Enter your password"
            )

            st.markdown("<br>", unsafe_allow_html=True)

            login_btn = st.form_submit_button(
                "🔓 Login to Triage Terminal",
                type="primary",
                use_container_width=True
            )

        # Back to patient portal
        if st.button(
            "← Back to Patient Portal",
            use_container_width=True,
            key="doctor_back_btn"
        ):
            st.session_state.role = "patient"
            st.rerun()

        # Credentials hint
        st.markdown("""
        <div style="background:#F0F4F8; border-radius:10px; padding:12px 16px;
                    margin-top:16px; font-size:12px; color:#8A9BB0;
                    text-align:center;">
            💡 Demo credentials:<br>
            Username: <strong>doctor</strong> &nbsp;|&nbsp;
            Password: <strong>doc123</strong>
        </div>
        """, unsafe_allow_html=True)

        # Handle login
        if login_btn:
            if not username or not password:
                st.error("❌ Please enter both username and password.")
            elif DOCTOR_CREDENTIALS.get(username.strip()) == password.strip():
                st.session_state.doctor_logged_in  = True
                st.session_state.doctor_username   = username.strip()
                st.session_state.role              = "doctor"
                st.toast(f"✅ Welcome, Dr. {username.title()}!", icon="👨‍⚕️")
                st.rerun()
            else:
                st.error("❌ Invalid username or password. Please try again.")