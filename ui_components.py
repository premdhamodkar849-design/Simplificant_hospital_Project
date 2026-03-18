import streamlit as st
import folium
from streamlit_folium import st_folium
import db_utils
import logic_utils
from config import DEFAULT_LAT, DEFAULT_LON, APP_NAME, APP_TAGLINE

# ─── INJECT CSS ───────────────────────────────────────────────────────────────

def inject_global_css():
    with open("styles.css", "r") as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# ─── TOP NAVIGATION ───────────────────────────────────────────────────────────

def render_topnav():
    st.markdown(f"""
    <div class="top-nav">
        <div>
            <div class="nav-logo">🏥 {APP_NAME}</div>
            <div class="nav-tagline">{APP_TAGLINE}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─── ROLE SWITCHER ────────────────────────────────────────────────────────────

def render_role_switcher():
    st.markdown("### 👤 Select Your Role")
    role = st.radio(
        label="role",
        options=["🏥 Patient", "👨‍⚕️ Doctor", "🔧 Staff / Admin"],
        horizontal=True,
        label_visibility="collapsed"
    )
    role_map = {
        "🏥 Patient": "patient",
        "👨‍⚕️ Doctor": "doctor",
        "🔧 Staff / Admin": "staff"
    }
    return role_map[role]

# ─── METRIC CARDS ─────────────────────────────────────────────────────────────

def render_metric_card(value, label, color="#E23744"):
    st.markdown(f"""
    <div class="metric-card" style="border-top-color: {color};">
        <div class="metric-value" style="color: {color};">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)

# ─── HOSPITAL CARD ────────────────────────────────────────────────────────────

def render_hospital_card(hospital: dict, user_lat=None, user_lon=None):
    available   = hospital["available_beds"]
    total       = hospital["total_beds"]
    badge       = logic_utils.get_bed_badge_config(available, total)
    is_full     = available == 0

    # Distance
    if user_lat and user_lon:
        dist_km  = logic_utils.get_distance_km(user_lat, user_lon, hospital["latitude"], hospital["longitude"])
        dist_str = logic_utils.format_distance(dist_km)
    else:
        dist_str = "📍 Pune"

    # Queue & ETA
    queue    = db_utils.get_queue_by_hospital(hospital["id"])
    eta_str  = logic_utils.calculate_eta(len(queue))

    card_class = "hospital-card full" if is_full else "hospital-card"

    st.markdown(f"""
    <div class="{card_class}">
        <div class="hospital-name">🏥 {hospital['name']}</div>
        <div class="hospital-meta">
            ⭐ {hospital['rating']} &nbsp;•&nbsp; {dist_str} &nbsp;•&nbsp; 📞 {hospital.get('phone', 'N/A')}
        </div>
        <div class="hospital-meta">{hospital.get('address', '')}</div>
        <div style="margin: 10px 0;">
            <span class="badge" style="background:{badge['bg']}; color:{badge['color']};">
                <span class="live-dot" style="background:{badge['color']};"></span>
                {badge['icon']} {badge['text']}
            </span>
        </div>
        <div style="font-size:14px; color:#2C3E50; margin-bottom:4px;">
            ⏱ <strong>{eta_str}</strong> &nbsp;•&nbsp; 
            👥 <strong>{len(queue)}</strong> patients waiting
        </div>
    </div>
    """, unsafe_allow_html=True)

    if is_full:
        st.button(
            "🔴 Hospital Full",
            key=f"book_{hospital['id']}",
            disabled=True
        )
    else:
        if st.button(
            f"Book a Bed →",
            key=f"book_{hospital['id']}",
            type="primary"
        ):
            st.session_state.booking_hospital = hospital
            st.session_state.show_booking_modal = True
            st.rerun()

    st.markdown("<hr style='margin:8px 0; border-color:#F0F0F0;'>", unsafe_allow_html=True)

# ─── BOOKING MODAL ────────────────────────────────────────────────────────────

def render_booking_modal(hospital: dict):
    st.markdown(f"### 📋 Book a Bed at {hospital['name']}")

    with st.form(key="booking_form"):
        name    = st.text_input("👤 Full Name", placeholder="Enter your full name")
        mobile  = st.text_input("📱 Mobile Number", placeholder="10-digit mobile number")
        
        wards       = db_utils.get_wards_by_hospital(hospital["id"])
        ward_options = {"No Preference": None}
        ward_options.update({w["name"]: w["id"] for w in wards})
        ward_choice = st.selectbox("🏨 Ward Preference", options=list(ward_options.keys()))
        
        urgency = st.radio(
            "🚦 Urgency Level",
            options=["normal", "urgent", "emergency"],
            format_func=lambda x: {"normal": "✅ Normal", "urgent": "⚡ Urgent", "emergency": "🚨 Emergency"}[x],
            horizontal=True
        )
        notes   = st.text_area("📝 Additional Notes (optional)", max_chars=200, placeholder="Describe symptoms briefly...")

        col_submit, col_cancel = st.columns(2)
        with col_submit:
            submitted = st.form_submit_button("✅ Confirm Booking", type="primary")
        with col_cancel:
            cancelled = st.form_submit_button("❌ Cancel")

    if cancelled:
        st.session_state.show_booking_modal = False
        st.session_state.booking_hospital   = None
        st.rerun()

    if submitted:
        # Validate
        if not logic_utils.validate_name(name):
            st.toast("❌ Please enter a valid name (min 2 characters)", icon="🚫")
            return
        if not logic_utils.validate_mobile(mobile):
            st.toast("❌ Please enter a valid 10-digit mobile number", icon="🚫")
            return

        # Check duplicate booking
        existing = db_utils.check_existing_booking(mobile, hospital["id"])
        if existing:
            st.toast("⚠️ You already have an active booking at this hospital!", icon="⚠️")
            return

        # Check beds available
        if hospital["available_beds"] == 0:
            st.toast("❌ No beds available at this hospital!", icon="🔴")
            return

        # Create booking
        ward_id = ward_options[ward_choice]
        patient = db_utils.create_patient_booking(
            name=name.strip(),
            mobile=mobile.strip(),
            hospital_id=hospital["id"],
            ward_id=ward_id,
            urgency=urgency,
            notes=notes.strip()
        )

        if patient:
            st.session_state.show_booking_modal = False
            st.session_state.booking_hospital   = None
            st.session_state.confirmed_patient  = patient
            st.session_state.confirmed_hospital = hospital
            st.toast(f"✅ Booking Confirmed! Your token is T-{str(patient['token_number']).zfill(3)}", icon="🏥")
            st.rerun()
        else:
            st.toast("❌ Booking failed. Please try again.", icon="🚫")

# ─── TOKEN CONFIRMATION CARD ──────────────────────────────────────────────────

def render_token_card(patient: dict, hospital: dict):
    token   = logic_utils.format_token(patient["token_number"])
    queue   = db_utils.get_queue_by_hospital(hospital["id"])
    pos     = logic_utils.calculate_queue_position(patient["id"], queue)
    eta     = logic_utils.calculate_eta(max(pos - 1, 0))
    urgency = logic_utils.get_urgency_config(patient["urgency"])

    # QR Code
    qr_payload = logic_utils.generate_qr_payload(patient)
    qr_b64     = logic_utils.generate_qr_image_base64(qr_payload)

    col_info, col_qr = st.columns([2, 1])

    with col_info:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #E23744 0%, #1A73E8 100%);
                    border-radius: 20px; padding: 28px; color: white;">
            <div style="font-size:12px; opacity:0.8; letter-spacing:1px; 
                        text-transform:uppercase; margin-bottom:4px;">Your Token</div>
            <div style="font-family:'Poppins',sans-serif; font-size:52px; 
                        font-weight:700; letter-spacing:2px;">{token}</div>
            <hr style="border-color:rgba(255,255,255,0.3); margin:12px 0;">
            <div style="font-size:15px;"><strong>👤 {patient['name']}</strong></div>
            <div style="font-size:13px; opacity:0.9; margin-top:4px;">
                🏥 {hospital['name']}
            </div>
            <div style="font-size:13px; opacity:0.9; margin-top:4px;">
                🚦 {urgency['label']}
            </div>
            <hr style="border-color:rgba(255,255,255,0.3); margin:12px 0;">
            <div style="font-size:15px;">⏱ <strong>{eta}</strong></div>
            <div style="font-size:13px; opacity:0.9; margin-top:4px;">
                📋 Queue Position: <strong>#{pos}</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_qr:
        st.markdown("**📱 Scan QR**")
        st.image(
            f"data:image/png;base64,{qr_b64}",
            width=150,
            caption=token
        )

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔙 Back to Hospital Search", type="primary"):
        st.session_state.confirmed_patient  = None
        st.session_state.confirmed_hospital = None
        st.rerun()

# ─── HOSPITAL MAP ─────────────────────────────────────────────────────────────

def render_hospital_map(hospitals: list, user_lat=None, user_lon=None):
    center_lat = user_lat or DEFAULT_LAT
    center_lon = user_lon or DEFAULT_LON

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=12,
        tiles="CartoDB positron"
    )

    for h in hospitals:
        available = h["available_beds"]
        if available == 0:
            color = "red"
        elif available <= 3:
            color = "orange"
        else:
            color = "green"

        queue    = db_utils.get_queue_by_hospital(h["id"])
        eta_str  = logic_utils.calculate_eta(len(queue))

        popup_html = f"""
        <div style='font-family:Inter,sans-serif; width:200px; padding:8px;'>
            <b style='font-size:14px;'>{h['name']}</b><br>
            <span style='color:{color}; font-weight:600;'>
                ● {available} beds available
            </span><br>
            <span style='color:#666; font-size:12px;'>⏱ {eta_str}</span><br>
            <span style='color:#666; font-size:12px;'>⭐ {h['rating']}</span>
        </div>
        """

        folium.Marker(
            location=[h["latitude"], h["longitude"]],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=f"🏥 {h['name']} — {available} beds",
            icon=folium.Icon(color=color, icon="plus-sign", prefix="glyphicon")
        ).add_to(m)

    if user_lat:
        folium.Marker(
            [user_lat, user_lon],
            tooltip="📍 You are here",
            icon=folium.Icon(color="blue", icon="user", prefix="glyphicon")
        ).add_to(m)

    return st_folium(m, width="100%", height=480, returned_objects=[])

# ─── QUEUE CARD (Doctor Terminal) ─────────────────────────────────────────────

def render_queue_card(patient: dict, hospital_id: str, queue: list, doctor_name: str):
    token    = logic_utils.format_token(patient["token_number"])
    urgency  = logic_utils.get_urgency_config(patient["urgency"])
    pos      = logic_utils.calculate_queue_position(patient["id"], queue)
    eta      = logic_utils.calculate_eta(max(pos - 1, 0))
    booked   = logic_utils.format_booking_time(patient["booking_time"])

    card_class = {
        "emergency": "queue-card queue-card-emergency",
        "urgent":    "queue-card queue-card-urgent",
        "normal":    "queue-card queue-card-normal"
    }.get(patient["urgency"], "queue-card")

    st.markdown(f"""
    <div class="{card_class}">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <span class="token-number">{token}</span>
                <span style="margin-left:12px;" class="patient-name">{patient['name']}</span>
            </div>
            <span class="badge" style="background:{urgency['bg']}; color:{urgency['color']};">
                {urgency['label']}
            </span>
        </div>
        <div style="font-size:13px; color:#95A5A6; margin-top:8px;">
            📅 {booked} &nbsp;•&nbsp; ⏱ {eta} &nbsp;•&nbsp; 📋 #{pos} in queue
        </div>
        <div style="font-size:13px; color:#2C3E50; margin-top:6px;">
            📝 {patient.get('notes') or 'No notes provided'}
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_admit, col_complete, col_notes = st.columns([1, 1, 2])

    with col_admit:
        if st.button("✅ Admit", key=f"admit_{patient['id']}", type="primary"):
            bed = db_utils.get_first_available_bed(hospital_id)
            if bed:
                db_utils.admit_patient(patient["id"], bed["id"])
                st.toast(f"✅ {patient['name']} admitted to bed {bed['bed_number']}", icon="🏥")
                st.rerun()
            else:
                st.toast("❌ No available beds to assign!", icon="🔴")

    with col_complete:
        if st.button("☑️ Complete", key=f"complete_{patient['id']}"):
            db_utils.complete_patient(patient["id"])
            st.toast(f"✅ {patient['name']} marked as completed", icon="✅")
            st.rerun()

    with col_notes:
        new_note = st.text_input(
            "Update notes",
            value=patient.get("notes") or "",
            key=f"note_{patient['id']}",
            label_visibility="collapsed",
            placeholder="✏️ Update triage notes..."
        )
        if new_note != (patient.get("notes") or ""):
            db_utils.update_patient_notes(patient["id"], new_note)

    st.markdown("<div style='margin-bottom:8px;'></div>", unsafe_allow_html=True)

# ─── ALERT PAGER ─────────────────────────────────────────────────────────────

def render_alert_pager(hospital_id: str):
    alerts = db_utils.get_active_alerts(hospital_id)

    if not alerts:
        st.success("✅ All clear — no active alerts")
        return

    st.markdown(f"### 🔔 {len(alerts)} Active Alert(s)")

    for alert in alerts:
        color    = "#C0392B" if alert["alert_type"] == "critical" else "#F39C12"
        bg_color = "#FFFAFA" if alert["alert_type"] == "critical" else "#FFFDF5"

        st.markdown(f"""
        <div style="border-left: 4px solid {color}; padding: 12px 16px;
                    background: {bg_color}; border-radius: 0 8px 8px 0;
                    margin-bottom: 10px;">
            <div style="font-weight:700; font-size:12px; text-transform:uppercase;
                        letter-spacing:0.5px; color:{color};">
                {alert['alert_type'].upper()}
            </div>
            <div style="font-size:14px; color:#2C3E50; margin-top:4px;">
                👨‍⚕️ {alert['triggered_by']}
            </div>
            <div style="font-size:13px; color:#555; margin-top:2px;">
                {alert.get('message') or ''}
            </div>
            <div style="font-size:11px; color:#95A5A6; margin-top:4px;">
                🕐 {alert['created_at'][:19].replace('T', ' ')}
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(f"✓ Resolve", key=f"resolve_{alert['id']}"):
            db_utils.resolve_alert(alert["id"])
            st.toast("✅ Alert resolved!", icon="✅")
            st.rerun()

# ─── BED MATRIX ───────────────────────────────────────────────────────────────

def render_bed_matrix(beds: list, staff_name: str = "staff"):
    if not beds:
        st.info("No beds found for this ward.")
        return

    status_config = {
        "available":   {"emoji": "🟢", "next": "occupied",   "label": "Mark Occupied"},
        "occupied":    {"emoji": "🔴", "next": "cleaning",   "label": "Mark Cleaning"},
        "cleaning":    {"emoji": "🟡", "next": "available",  "label": "Mark Available"},
        "maintenance": {"emoji": "⚫", "next": "available",  "label": "Mark Available"},
    }

    # Legend
    st.markdown("""
    <div style="display:flex; gap:16px; margin-bottom:12px; flex-wrap:wrap;">
        <span>🟢 Available</span>
        <span>🔴 Occupied</span>
        <span>🟡 Cleaning</span>
        <span>⚫ Maintenance</span>
    </div>
    """, unsafe_allow_html=True)

    # Stats
    status_counts = {}
    for bed in beds:
        status_counts[bed["status"]] = status_counts.get(bed["status"], 0) + 1

    stat_cols = st.columns(4)
    with stat_cols[0]:
        render_metric_card(status_counts.get("available", 0),   "Available",   "#2ECC71")
    with stat_cols[1]:
        render_metric_card(status_counts.get("occupied", 0),    "Occupied",    "#C0392B")
    with stat_cols[2]:
        render_metric_card(status_counts.get("cleaning", 0),    "Cleaning",    "#F39C12")
    with stat_cols[3]:
        render_metric_card(status_counts.get("maintenance", 0), "Maintenance", "#95A5A6")

    st.markdown("<br>", unsafe_allow_html=True)

    # Grid — 10 per row
    cols_per_row = 10
    rows = [beds[i:i + cols_per_row] for i in range(0, len(beds), cols_per_row)]

    for row in rows:
        grid_cols = st.columns(len(row))
        for col, bed in zip(grid_cols, row):
            cfg = status_config.get(bed["status"], status_config["available"])
            with col:
                if st.button(
                    f"{cfg['emoji']}\n{bed['bed_number']}",
                    key=f"bed_{bed['id']}",
                    help=f"{cfg['label']} | Last updated: {bed['last_updated'][:10]}"
                ):
                    db_utils.update_bed_status(bed["id"], cfg["next"], staff_name)
                    st.toast(f"Bed {bed['bed_number']} → {cfg['next']}", icon="🛏️")
                    st.rerun()