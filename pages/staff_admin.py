import streamlit as st
import ui_components as ui
import db_utils
import logic_utils
import time

def render():
    # ── Top bar with logout ────────────────────────────────────────────────
    top_left, top_right = st.columns([5, 1])
    with top_left:
        username = st.session_state.get("staff_username", "Staff")
        st.markdown(f"""
        <div style="padding:8px 0;">
            <div style="font-family:'Poppins',sans-serif; font-size:20px;
                        font-weight:800; color:#1A73E8;">
                🏥 SIMPLIFICANT
            </div>
            <div style="font-size:12px; color:#8A9BB0;">
                🔧 Admin Panel &nbsp;•&nbsp;
                Logged in as <strong>{username.title()}</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with top_right:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.staff_logged_in = False
            st.session_state.staff_username  = ""
            st.session_state.role            = "patient"
            st.rerun()

    # ── Page Header ────────────────────────────────────────────────────────
    st.markdown("## 🔧 Staff / Admin Control Center")
    st.markdown("Manage hospitals, beds, wards and respond to alerts.")
    st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)

    # ── Session State ──────────────────────────────────────────────────────
    if "staff_name" not in st.session_state:
        st.session_state.staff_name = "Staff"
    if "selected_hospital_staff" not in st.session_state:
        st.session_state.selected_hospital_staff = None
    if "show_register_form" not in st.session_state:
        st.session_state.show_register_form = False
    if "ward_rows" not in st.session_state:
        st.session_state.ward_rows = 1

    # ── Staff Name ─────────────────────────────────────────────────────────
    staff_col, _ = st.columns([2, 3])
    with staff_col:
        staff_name = st.text_input(
            "👤 Your Name",
            value=st.session_state.staff_name,
            placeholder="Enter your name..."
        )
        st.session_state.staff_name = staff_name

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Three Column Layout ────────────────────────────────────────────────
    left_col, mid_col, right_col = st.columns([1, 2, 1])

    # ════════════════════════════════════════════════════════════════════════
    # LEFT — FACILITY PANEL
    # ════════════════════════════════════════════════════════════════════════
    with left_col:
        st.markdown("### 🏥 Facility Panel")

        hospitals      = db_utils.get_all_hospitals()
        hospital_map   = {h["name"]: h for h in hospitals}
        hospital_names = list(hospital_map.keys())

        if hospital_names:
            selected_name = st.selectbox(
                "Select Hospital",
                options=hospital_names,
                key="staff_hospital_select"
            )
            selected_hospital = hospital_map[selected_name]
            st.session_state.selected_hospital_staff = selected_hospital

            badge = logic_utils.get_bed_badge_config(
                selected_hospital["available_beds"],
                selected_hospital["total_beds"]
            )
            st.markdown(f"""
            <div style="background:#FFFFFF; border-radius:12px; padding:16px;
                        box-shadow:0 2px 12px rgba(0,0,0,0.06); margin-top:8px;">
                <div style="font-weight:700; color:#1A2332; font-size:15px;">
                    {selected_hospital['name']}
                </div>
                <div style="font-size:12px; color:#8A9BB0; margin-top:4px;">
                    📍 {selected_hospital.get('address', 'N/A')}
                </div>
                <div style="font-size:12px; color:#8A9BB0; margin-top:2px;">
                    📞 {selected_hospital.get('phone', 'N/A')}
                </div>
                <div style="margin-top:8px;">
                    <span class="badge"
                          style="background:{badge['bg']}; color:{badge['color']};">
                        {badge['icon']} {badge['text']}
                    </span>
                </div>
                <div style="font-size:12px; color:#8A9BB0; margin-top:6px;">
                    Total Beds: {selected_hospital['total_beds']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("No hospitals yet. Register one below.")
            selected_hospital = None

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button(
            "➕ Register New Hospital",
            type="primary",
            use_container_width=True
        ):
            st.session_state.show_register_form = not st.session_state.show_register_form
            st.rerun()

        # ── Register Hospital Form ─────────────────────────────────────────
        if st.session_state.show_register_form:
            st.markdown("#### 📋 New Hospital Details")

            with st.form(key="register_hospital_form"):
                h_name    = st.text_input("Hospital Name *", placeholder="e.g. City Hospital")
                h_address = st.text_input("Address",         placeholder="e.g. MG Road, Pune")
                h_phone   = st.text_input("Phone",           placeholder="e.g. 020-12345678")

                lat_col, lon_col = st.columns(2)
                with lat_col:
                    h_lat = st.number_input("Latitude *",  value=18.5204, format="%.4f")
                with lon_col:
                    h_lon = st.number_input("Longitude *", value=73.8567, format="%.4f")

                st.markdown("**🏨 Wards** — Add at least one ward:")

                ward_data = []
                for i in range(st.session_state.ward_rows):
                    st.markdown(f"*Ward {i+1}*")
                    wc1, wc2, wc3, wc4 = st.columns([2, 2, 1, 1])
                    with wc1:
                        w_name = st.text_input(
                            "Name", placeholder="General", key=f"wname_{i}"
                        )
                    with wc2:
                        w_type = st.selectbox(
                            "Type",
                            options=["general", "icu", "emergency", "pediatric"],
                            key=f"wtype_{i}"
                        )
                    with wc3:
                        w_count = st.number_input(
                            "Beds", min_value=1, max_value=100,
                            value=10, key=f"wcount_{i}"
                        )
                    with wc4:
                        w_prefix = st.text_input(
                            "Prefix", value="G", max_chars=3, key=f"wprefix_{i}"
                        )
                    ward_data.append({
                        "name":   w_name,
                        "type":   w_type,
                        "count":  w_count,
                        "prefix": w_prefix
                    })

                add_ward_btn = st.form_submit_button("➕ Add Another Ward")
                submit_btn   = st.form_submit_button(
                    "✅ Register Hospital", type="primary"
                )

            if add_ward_btn:
                st.session_state.ward_rows += 1
                st.rerun()

            if submit_btn:
                if not h_name.strip():
                    st.toast("❌ Hospital name is required!", icon="🚫")
                else:
                    new_hospital = db_utils.register_hospital(
                        name=h_name.strip(), address=h_address.strip(),
                        lat=h_lat, lng=h_lon, phone=h_phone.strip()
                    )
                    if new_hospital:
                        for ward in ward_data:
                            if ward["name"].strip():
                                new_ward = db_utils.create_ward(
                                    hospital_id=new_hospital["id"],
                                    name=ward["name"].strip(),
                                    ward_type=ward["type"],
                                    total_beds=ward["count"]
                                )
                                if new_ward:
                                    db_utils.bulk_create_beds(
                                        hospital_id=new_hospital["id"],
                                        ward_id=new_ward["id"],
                                        prefix=ward["prefix"].upper(),
                                        count=ward["count"]
                                    )
                        st.session_state.show_register_form = False
                        st.session_state.ward_rows          = 1
                        st.toast(f"✅ {h_name} registered successfully!", icon="🏥")
                        st.rerun()
                    else:
                        st.toast("❌ Failed to register hospital.", icon="🚫")

    # ════════════════════════════════════════════════════════════════════════
    # MIDDLE — BED MATRIX
    # ════════════════════════════════════════════════════════════════════════
    with mid_col:
        st.markdown("### 🛏️ Bed Matrix")

        if not st.session_state.selected_hospital_staff:
            st.info("Select a hospital from the left panel.")
        else:
            hospital = st.session_state.selected_hospital_staff
            wards    = db_utils.get_wards_by_hospital(hospital["id"])

            if not wards:
                st.warning("No wards found. Register a hospital with wards first.")
            else:
                ward_map           = {w["name"]: w for w in wards}
                selected_ward_name = st.selectbox(
                    "🏨 Select Ward",
                    options=list(ward_map.keys()),
                    key="bed_matrix_ward"
                )
                selected_ward = ward_map[selected_ward_name]

                st.markdown(f"""
                <div style="background:#EBF5FB; border-radius:8px; padding:10px 16px;
                            margin-bottom:16px; font-size:13px; color:#1A73E8;">
                    <strong>{selected_ward['name']}</strong> —
                    Type: {selected_ward['ward_type'].upper()} —
                    Total: {selected_ward['total_beds']} beds
                </div>
                """, unsafe_allow_html=True)

                beds = db_utils.get_beds_by_ward(selected_ward["id"])

                if not beds:
                    st.warning("No beds in this ward yet.")
                    st.markdown("#### ➕ Add Beds to This Ward")
                    with st.form(key="add_beds_form"):
                        bed_count  = st.number_input(
                            "Number of Beds", min_value=1, max_value=100, value=10
                        )
                        bed_prefix = st.text_input(
                            "Bed Number Prefix",
                            value=selected_ward["name"][:1].upper(),
                            max_chars=3
                        )
                        add_beds_btn = st.form_submit_button(
                            "✅ Add Beds", type="primary"
                        )
                    if add_beds_btn:
                        db_utils.bulk_create_beds(
                            hospital_id=hospital["id"],
                            ward_id=selected_ward["id"],
                            prefix=bed_prefix.upper(),
                            count=bed_count
                        )
                        st.toast(
                            f"✅ {bed_count} beds added to {selected_ward['name']}!",
                            icon="🛏️"
                        )
                        st.rerun()
                else:
                    ui.render_bed_matrix(beds, staff_name=staff_name)

            st.markdown("<br>", unsafe_allow_html=True)

            st.markdown("### ⚡ Quick Actions")
            qa1, qa2 = st.columns(2)
            with qa1:
                if st.button(
                    "🟡 Mark All Cleaning → Available",
                    use_container_width=True
                ):
                    all_beds = db_utils.get_beds_by_hospital(hospital["id"])
                    count    = 0
                    for bed in all_beds:
                        if bed["status"] == "cleaning":
                            db_utils.update_bed_status(
                                bed["id"], "available", staff_name
                            )
                            count += 1
                    st.toast(f"✅ {count} beds marked available!", icon="🟢")
                    st.rerun()
            with qa2:
                if st.button("📊 Refresh Bed Counts", use_container_width=True):
                    st.toast("✅ Bed counts refreshed!", icon="🔄")
                    st.rerun()

    # ════════════════════════════════════════════════════════════════════════
    # RIGHT — ALERT PAGER
    # ════════════════════════════════════════════════════════════════════════
    with right_col:
        st.markdown("### 🔔 Alert Pager")

        if not st.session_state.selected_hospital_staff:
            st.info("Select a hospital to see alerts.")
        else:
            hospital = st.session_state.selected_hospital_staff
            ui.render_alert_pager(hospital["id"])

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("### 📊 Today's Stats")

            try:
                all_patients = (
                    db_utils.supabase
                    .table("patients")
                    .select("*")
                    .eq("hospital_id", hospital["id"])
                    .execute()
                )
                patients  = all_patients.data or []
                waiting   = len([p for p in patients if p["status"] == "waiting"])
                admitted  = len([p for p in patients if p["status"] == "admitted"])
                completed = len([p for p in patients if p["status"] == "completed"])

                st.markdown(f"""
                <div style="background:#FFFFFF; border-radius:12px; padding:16px;
                            box-shadow:0 2px 12px rgba(0,0,0,0.06);">
                    <div style="display:flex; justify-content:space-between;
                                margin-bottom:8px;">
                        <span style="color:#1A73E8; font-weight:600;">⏳ Waiting</span>
                        <span style="font-weight:700; color:#1A2332;">{waiting}</span>
                    </div>
                    <div style="display:flex; justify-content:space-between;
                                margin-bottom:8px;">
                        <span style="color:#E23744; font-weight:600;">🏥 Admitted</span>
                        <span style="font-weight:700; color:#1A2332;">{admitted}</span>
                    </div>
                    <div style="display:flex; justify-content:space-between;">
                        <span style="color:#2ECC71; font-weight:600;">✅ Completed</span>
                        <span style="font-weight:700; color:#1A2332;">{completed}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Could not load stats: {e}")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.toggle("🔄 Auto Refresh", value=True, key="staff_auto_refresh"):
            time.sleep(5)
            st.rerun()