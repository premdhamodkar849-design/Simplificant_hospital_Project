import streamlit as st
import ui_components as ui
import db_utils
import logic_utils
import time

def render():
    # ── Page Header ────────────────────────────────────────────────────────
    st.markdown("## 👨‍⚕️ Doctor's Triage Terminal")
    st.markdown("Manage incoming patients, assign beds, and page for assistance.")
    st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)

    # ── Session State ──────────────────────────────────────────────────────
    if "doctor_name" not in st.session_state:
        st.session_state.doctor_name = "Dr. Smith"
    if "selected_hospital_doctor" not in st.session_state:
        st.session_state.selected_hospital_doctor = None

    # ── Top Controls ───────────────────────────────────────────────────────
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 2, 1])

    with ctrl_col1:
        hospitals     = db_utils.get_all_hospitals()
        hospital_map  = {h["name"]: h for h in hospitals}
        hospital_names = list(hospital_map.keys())

        if not hospital_names:
            st.warning("No hospitals registered yet.")
            return

        selected_name = st.selectbox(
            "🏥 Select Hospital",
            options=hospital_names,
            key="doctor_hospital_select"
        )
        selected_hospital = hospital_map[selected_name]

    with ctrl_col2:
        doctor_name = st.text_input(
            "👨‍⚕️ Your Name",
            value=st.session_state.doctor_name,
            placeholder="Enter your name..."
        )
        st.session_state.doctor_name = doctor_name

    with ctrl_col3:
        st.markdown("<br>", unsafe_allow_html=True)
        auto_refresh = st.toggle("🔄 Auto Refresh", value=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Fetch Queue ────────────────────────────────────────────────────────
    raw_queue = db_utils.get_queue_by_hospital(selected_hospital["id"])
    queue     = logic_utils.sort_queue(raw_queue)

    # ── Metrics Row ────────────────────────────────────────────────────────
    emergency_count = len([p for p in queue if p["urgency"] == "emergency"])
    urgent_count    = len([p for p in queue if p["urgency"] == "urgent"])
    normal_count    = len([p for p in queue if p["urgency"] == "normal"])
    available_beds  = selected_hospital["available_beds"]

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        ui.render_metric_card(len(queue),       "Waiting",        "#1A73E8")
    with m2:
        ui.render_metric_card(emergency_count,  "Emergencies",    "#C0392B")
    with m3:
        ui.render_metric_card(urgent_count,     "Urgent",         "#F39C12")
    with m4:
        ui.render_metric_card(available_beds,   "Available Beds", "#2ECC71")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Main Layout: Queue + Sidebar ───────────────────────────────────────
    queue_col, sidebar_col = st.columns([2, 1])

    with queue_col:
        # Queue header
        st.markdown(f"### 📋 Live Queue — {selected_hospital['name']}")

        if not queue:
            st.markdown("""
            <div style="background:#EAFAF1; border-radius:12px; padding:32px;
                        text-align:center; border: 2px dashed #2ECC71;">
                <div style="font-size:48px;">✅</div>
                <div style="font-family:'Poppins',sans-serif; font-size:18px;
                            font-weight:600; color:#2ECC71; margin-top:8px;">
                    Queue is Empty!
                </div>
                <div style="color:#95A5A6; margin-top:4px;">
                    No patients waiting right now.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Emergency patients first (with visual separator)
            emergency_patients = [p for p in queue if p["urgency"] == "emergency"]
            other_patients     = [p for p in queue if p["urgency"] != "emergency"]

            if emergency_patients:
                st.markdown("""
                <div style="background:#FDECEA; border-radius:8px; padding:8px 16px;
                            margin-bottom:12px; border-left:4px solid #C0392B;">
                    <span style="color:#C0392B; font-weight:700; font-size:13px;">
                        🚨 EMERGENCY PATIENTS — IMMEDIATE ATTENTION REQUIRED
                    </span>
                </div>
                """, unsafe_allow_html=True)

                for patient in emergency_patients:
                    ui.render_queue_card(
                        patient,
                        selected_hospital["id"],
                        queue,
                        doctor_name
                    )

            if other_patients:
                if emergency_patients:
                    st.markdown("""
                    <div style="background:#F5F5F5; border-radius:8px; padding:8px 16px;
                                margin-bottom:12px; margin-top:8px;">
                        <span style="color:#95A5A6; font-weight:600; font-size:13px;">
                            📋 STANDARD QUEUE
                        </span>
                    </div>
                    """, unsafe_allow_html=True)

                for patient in other_patients:
                    ui.render_queue_card(
                        patient,
                        selected_hospital["id"],
                        queue,
                        doctor_name
                    )

    with sidebar_col:
        # ── Page for Assistance ────────────────────────────────────────────
        st.markdown("### 🔔 Page for Assistance")

        with st.form(key="alert_form"):
            alert_type = st.selectbox(
                "Alert Type",
                options=["assistance", "critical", "equipment", "medication"],
                format_func=lambda x: {
                    "assistance":  "🙋 Assistance Needed",
                    "critical":    "🚨 Critical Emergency",
                    "equipment":   "🔧 Equipment Required",
                    "medication":  "💊 Medication Needed"
                }[x]
            )
            alert_msg = st.text_input(
                "Message (optional)",
                placeholder="Brief description...",
                max_chars=100
            )
            send_alert = st.form_submit_button("🔔 Send Alert", type="primary")

        if send_alert:
            db_utils.create_alert(
                hospital_id  = selected_hospital["id"],
                triggered_by = doctor_name,
                alert_type   = alert_type,
                message      = alert_msg
            )
            st.toast(f"🔔 Alert sent to staff!", icon="🔔")
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Quick Stats ────────────────────────────────────────────────────
        st.markdown("### 📊 Ward Overview")

        wards = db_utils.get_wards_by_hospital(selected_hospital["id"])
        if wards:
            for ward in wards:
                beds         = db_utils.get_beds_by_ward(ward["id"])
                available    = len([b for b in beds if b["status"] == "available"])
                occupied     = len([b for b in beds if b["status"] == "occupied"])
                total        = len(beds)
                badge        = logic_utils.get_bed_badge_config(available, total)

                st.markdown(f"""
                <div style="background:#FFFFFF; border-radius:10px; padding:12px 16px;
                            margin-bottom:8px; box-shadow:0 2px 8px rgba(0,0,0,0.06);
                            border-left: 3px solid {badge['color']};">
                    <div style="font-weight:600; color:#2C3E50; font-size:14px;">
                        {ward['name']}
                    </div>
                    <div style="font-size:12px; color:#95A5A6; margin-top:2px;">
                        🟢 {available} free &nbsp;•&nbsp; 🔴 {occupied} occupied 
                        &nbsp;•&nbsp; Total: {total}
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No wards configured yet.")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Active Alerts ──────────────────────────────────────────────────
        st.markdown("### 🚨 Active Alerts")
        active_alerts = db_utils.get_active_alerts(selected_hospital["id"])
        if active_alerts:
            st.warning(f"{len(active_alerts)} unresolved alert(s)")
            for alert in active_alerts:
                st.markdown(f"""
                <div style="background:#FFF9F0; border-left:3px solid #F39C12;
                            padding:8px 12px; border-radius:0 8px 8px 0;
                            margin-bottom:6px; font-size:13px;">
                    <strong>{alert['alert_type'].upper()}</strong>
                    — {alert['triggered_by']}<br>
                    <span style="color:#95A5A6;">
                        {alert.get('message') or ''}
                    </span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("✅ No active alerts")

    # ── Auto Refresh ───────────────────────────────────────────────────────
    if auto_refresh:
        time.sleep(5)
        st.rerun()