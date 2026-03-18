import streamlit as st
import ui_components as ui

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SIMPLIFICANT",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

ui.inject_global_css()

# ── Session State Defaults ─────────────────────────────────────────────────────
defaults = {
    "role":                "patient",
    "doctor_logged_in":    False,
    "doctor_username":     "",
    "staff_logged_in":     False,
    "staff_username":      "",
    "booking_hospital":    None,
    "show_booking_modal":  False,
    "confirmed_patient":   None,
    "confirmed_hospital":  None,
    "location_search":     "",
    "show_settings":       False,
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ── Role Router ────────────────────────────────────────────────────────────────
role = st.session_state.role

if role == "patient":
    from pages import patient_portal
    patient_portal.render()

elif role == "doctor":
    from pages import doctor_login
    doctor_login.render()

elif role == "staff":
    from pages import staff_login
    staff_login.render()