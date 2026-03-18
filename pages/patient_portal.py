import streamlit as st
import ui_components as ui
import db_utils
import logic_utils

def render():
    # ── Session State ──────────────────────────────────────────────────────
    defaults = {
        "show_booking_modal":  False,
        "booking_hospital":    None,
        "confirmed_patient":   None,
        "confirmed_hospital":  None,
        "location_search":     "",
        "show_settings":       False,
        "show_doctor_login":   False,
        "show_staff_login":    False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    # ── Token Confirmation Screen ──────────────────────────────────────────
    if st.session_state.confirmed_patient and st.session_state.confirmed_hospital:
        _render_navbar()
        st.markdown("<br>", unsafe_allow_html=True)
        ui.render_token_card(
            st.session_state.confirmed_patient,
            st.session_state.confirmed_hospital
        )
        return

    # ── Booking Modal Screen ───────────────────────────────────────────────
    if st.session_state.show_booking_modal and st.session_state.booking_hospital:
        _render_navbar()
        st.markdown("<br>", unsafe_allow_html=True)
        ui.render_booking_modal(st.session_state.booking_hospital)
        return

    # ── Main Portal ────────────────────────────────────────────────────────
    _render_navbar()
    st.markdown("<br>", unsafe_allow_html=True)
    _render_main_content()


def _render_navbar():
    logo_col, search_col, menu_col = st.columns([2, 5, 1])

    with logo_col:
        st.markdown(
            """<div style="padding:8px 0;">
                <div style="font-family:'Poppins',sans-serif;font-size:20px;
                            font-weight:800;color:#1A73E8;line-height:1;">
                    🏥 SIMPLIFICANT
                </div>
                <div style="font-size:11px;color:#8A9BB0;margin-top:2px;">
                    Emergency Response Network
                </div>
            </div>""",
            unsafe_allow_html=True
        )

    with search_col:
        st.text_input(
            label="location",
            placeholder="📍 Search location (e.g. Baner, Koregaon Park...)",
            label_visibility="collapsed",
            key="location_search_input"
        )

    with menu_col:
        with st.popover("☰", use_container_width=True):
            st.markdown(
                """<div style="font-family:'Poppins',sans-serif;font-weight:700;
                              font-size:14px;color:#1A2332;margin-bottom:12px;
                              padding-bottom:8px;border-bottom:1px solid #E8EDF2;">
                    Menu
                </div>""",
                unsafe_allow_html=True
            )

            if st.button(
                "⚙️ Settings",
                use_container_width=True,
                key="menu_settings"
            ):
                st.toast("Settings coming soon!", icon="⚙️")

            st.markdown(
                """<div style="height:1px;background:#F0F4F8;margin:8px 0;"></div>
                   <div style="font-size:11px;color:#8A9BB0;font-weight:600;
                               text-transform:uppercase;letter-spacing:0.8px;
                               margin-bottom:6px;">
                    Staff Access
                </div>""",
                unsafe_allow_html=True
            )

            if st.button(
                "👨‍⚕️ Doctor Login",
                use_container_width=True,
                key="menu_doctor_login",
                type="primary"
            ):
                st.session_state.role = "doctor"
                st.rerun()

            if st.button(
                "🔧 Staff Login",
                use_container_width=True,
                key="menu_staff_login"
            ):
                st.session_state.role = "staff"
                st.rerun()

    st.markdown(
        """<div style="height:2px;
                       background:linear-gradient(90deg,#1A73E8,#42A5F5,#E8F4FD);
                       border-radius:2px;margin-bottom:16px;"></div>""",
        unsafe_allow_html=True
    )


def _render_main_content():
    all_hospitals   = db_utils.get_all_hospitals()
    location_search = st.session_state.get("location_search_input", "")

    # ── Filter ─────────────────────────────────────────────────────────────
    if location_search:
        filtered = [
            h for h in all_hospitals
            if location_search.lower() in h["name"].lower()
            or location_search.lower() in (h.get("address") or "").lower()
        ]
    else:
        filtered = all_hospitals

    # Sort: available first, then by beds desc
    filtered = sorted(
        filtered,
        key=lambda h: (-int(h["available_beds"] > 0), -h["available_beds"])
    )

    # ── Two Column Layout ──────────────────────────────────────────────────
    map_col, list_col = st.columns([1.2, 1])

    # ── LEFT: Map ──────────────────────────────────────────────────────────
    with map_col:
        total_available = sum(h["available_beds"] for h in all_hospitals)
        accepting       = len([h for h in all_hospitals if h["available_beds"] > 0])

        st.markdown(
            f"""<div style="background:linear-gradient(135deg,#1A73E8,#0D47A1);
                            border-radius:14px;padding:14px 20px;margin-bottom:14px;
                            display:flex;justify-content:space-between;align-items:center;">
                <div>
                    <div style="font-family:'Poppins',sans-serif;font-size:15px;
                                font-weight:700;color:#FFFFFF;">
                        🗺️ Live Hospital Map
                    </div>
                    <div style="font-size:12px;color:rgba(255,255,255,0.75);margin-top:2px;">
                        {len(all_hospitals)} hospitals • {total_available} beds available
                    </div>
                </div>
                <div style="background:rgba(255,255,255,0.15);border-radius:20px;
                            padding:4px 12px;font-size:12px;font-weight:600;color:#FFFFFF;">
                    {accepting} Accepting
                </div>
            </div>""",
            unsafe_allow_html=True
        )

        ui.render_hospital_map(filtered)

    # ── RIGHT: Hospital List ───────────────────────────────────────────────
    with list_col:
        available_count = len([h for h in filtered if h["available_beds"] > 0])
        full_count      = len([h for h in filtered if h["available_beds"] == 0])

        st.markdown(
            f"""<div style="display:flex;justify-content:space-between;
                            align-items:center;margin-bottom:14px;">
                <div>
                    <div style="font-family:'Poppins',sans-serif;font-size:16px;
                                font-weight:700;color:#1A2332;">
                        🏥 Nearby Hospitals
                    </div>
                    <div style="font-size:12px;color:#8A9BB0;margin-top:2px;">
                        <span style="color:#1E8449;font-weight:600;">
                            {available_count} available
                        </span>
                        &nbsp;•&nbsp;
                        <span style="color:#C0392B;font-weight:600;">
                            {full_count} full
                        </span>
                    </div>
                </div>
            </div>""",
            unsafe_allow_html=True
        )

        if not filtered:
            st.markdown(
                """<div style="background:#F8FAFC;border-radius:16px;padding:40px;
                               text-align:center;border:2px dashed #CBD5E1;">
                    <div style="font-size:36px;">🔍</div>
                    <div style="font-family:'Poppins',sans-serif;font-size:15px;
                                font-weight:600;color:#1A2332;margin-top:8px;">
                        No hospitals found
                    </div>
                    <div style="font-size:13px;color:#8A9BB0;margin-top:4px;">
                        Try searching a different area.
                    </div>
                </div>""",
                unsafe_allow_html=True
            )
        else:
            # Available hospitals first
            for hospital in [h for h in filtered if h["available_beds"] > 0]:
                _render_hospital_card(hospital)

            # Full hospitals at the bottom
            full_hospitals = [h for h in filtered if h["available_beds"] == 0]
            if full_hospitals:
                st.markdown(
                    """<div style="background:#FEF2F2;border-radius:8px;
                                   padding:8px 16px;margin:8px 0 12px;
                                   border-left:3px solid #C0392B;">
                        <span style="color:#C0392B;font-weight:600;font-size:13px;">
                            🔴 Currently Full
                        </span>
                    </div>""",
                    unsafe_allow_html=True
                )
                for hospital in full_hospitals:
                    _render_hospital_card(hospital)

    # ── Token Lookup ───────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """<div style="height:2px;
                       background:linear-gradient(90deg,#1A73E8,#42A5F5,#E8F4FD);
                       border-radius:2px;margin-bottom:20px;"></div>
           <div style="font-family:'Poppins',sans-serif;font-size:16px;
                       font-weight:700;color:#1A2332;margin-bottom:4px;">
               🎫 Already Booked? Check Your Status
           </div>
           <div style="font-size:13px;color:#8A9BB0;margin-bottom:14px;">
               Enter your token number to see your queue position and wait time.
           </div>""",
        unsafe_allow_html=True
    )

    t_col, b_col = st.columns([4, 1])
    with t_col:
        token_input = st.text_input(
            label="token_lookup",
            placeholder="Enter token number (e.g. 42 or T-042)",
            label_visibility="collapsed"
        )
    with b_col:
        check_btn = st.button(
            "🔍 Check",
            type="primary",
            use_container_width=True
        )

    if check_btn and token_input:
        try:
            token_num = int(
                token_input.replace("T-", "").replace("t-", "").strip()
            )
            res = db_utils.supabase.table("patients") \
                .select("*").eq("token_number", token_num).single().execute()
            patient = res.data

            if patient:
                hospital     = db_utils.get_hospital_by_id(patient["hospital_id"])
                queue        = db_utils.get_queue_by_hospital(patient["hospital_id"])
                pos          = logic_utils.calculate_queue_position(patient["id"], queue)
                eta          = logic_utils.calculate_eta(max(pos - 1, 0))
                status_color = {
                    "waiting":   "#1A73E8",
                    "admitted":  "#2ECC71",
                    "completed": "#8A9BB0",
                    "cancelled": "#C0392B"
                }.get(patient["status"], "#1A73E8")
                pos_display  = f"#{pos}" if pos > 0 else "N/A"
                hosp_name    = hospital["name"] if hospital else "N/A"
                token_str    = str(patient['token_number']).zfill(3)

                st.markdown(
                    f"""<div style="background:#FFFFFF;border-radius:14px;padding:20px;
                                   box-shadow:0 4px 20px rgba(0,0,0,0.07);
                                   border:1px solid #E8EDF2;margin-top:12px;
                                   border-left:5px solid {status_color};">
                        <div style="display:flex;justify-content:space-between;
                                    align-items:center;margin-bottom:14px;">
                            <div style="font-family:'Poppins',sans-serif;font-size:22px;
                                        font-weight:700;color:#1A73E8;">
                                T-{token_str}
                            </div>
                            <div style="background:{status_color};color:white;
                                        padding:3px 12px;border-radius:20px;
                                        font-size:11px;font-weight:700;
                                        text-transform:uppercase;">
                                {patient['status']}
                            </div>
                        </div>
                        <div style="display:grid;grid-template-columns:1fr 1fr;
                                    gap:10px;font-size:13px;">
                            <div>
                                <span style="color:#8A9BB0;">Patient</span><br>
                                <strong>{patient['name']}</strong>
                            </div>
                            <div>
                                <span style="color:#8A9BB0;">Hospital</span><br>
                                <strong>{hosp_name}</strong>
                            </div>
                            <div>
                                <span style="color:#8A9BB0;">Est. Wait</span><br>
                                <strong style="color:#1A73E8;">{eta}</strong>
                            </div>
                            <div>
                                <span style="color:#8A9BB0;">Queue Position</span><br>
                                <strong style="color:#1A73E8;">{pos_display}</strong>
                            </div>
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
            else:
                st.warning("No booking found with that token number.")
        except Exception:
            st.warning("Please enter a valid token number.")


def _render_hospital_card(hospital: dict):
    available   = hospital["available_beds"]
    total       = hospital["total_beds"]
    badge       = logic_utils.get_bed_badge_config(available, total)
    is_full     = available == 0
    queue       = db_utils.get_queue_by_hospital(hospital["id"])
    eta_str     = logic_utils.calculate_eta(len(queue))
    occupancy   = round(((total - available) / total) * 100) if total > 0 else 0
    bar_color   = "#C0392B" if is_full else "#F39C12" if available <= 3 else "#1A73E8"
    opacity     = "opacity:0.6;" if is_full else ""
    name        = hospital["name"]
    address     = hospital.get("address", "Pune")
    rating      = hospital["rating"]
    phone       = hospital.get("phone", "N/A")
    queue_count = len(queue)
    bed_text    = badge["text"]
    bed_bg      = badge["bg"]
    dot_color   = badge["color"]

    st.markdown(
        f"""<div style="background:#FFFFFF;border-radius:14px;margin-bottom:14px;
                        box-shadow:0 2px 14px rgba(0,0,0,0.07);
                        border:1px solid #E8EDF2;overflow:hidden;{opacity}">
            <div style="height:4px;
                        background:linear-gradient(90deg,{bar_color},{bar_color}88);
                        width:100%;"></div>
            <div style="padding:16px 18px;">
                <div style="display:flex;justify-content:space-between;
                            align-items:flex-start;margin-bottom:10px;">
                    <div>
                        <div style="font-family:'Poppins',sans-serif;font-size:15px;
                                    font-weight:700;color:#1A2332;">
                            🏥 {name}
                        </div>
                        <div style="font-size:12px;color:#8A9BB0;margin-top:2px;">
                            📍 {address}
                        </div>
                    </div>
                    <div style="background:#1A73E8;color:white;font-size:12px;
                                font-weight:700;padding:3px 8px;border-radius:6px;
                                white-space:nowrap;">
                        ⭐ {rating}
                    </div>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
                    <div style="background:{bed_bg};color:{dot_color};
                                padding:4px 10px;border-radius:20px;
                                font-size:12px;font-weight:600;">
                        {bed_text}
                    </div>
                    <div style="background:#EBF5FB;color:#1A73E8;
                                padding:4px 10px;border-radius:20px;
                                font-size:12px;font-weight:600;">
                        ⏱ {eta_str}
                    </div>
                    <div style="background:#F0F4F8;color:#1A2332;
                                padding:4px 10px;border-radius:20px;
                                font-size:12px;font-weight:600;">
                        👥 {queue_count} waiting
                    </div>
                </div>
                <div style="margin-bottom:12px;">
                    <div style="display:flex;justify-content:space-between;
                                font-size:11px;color:#8A9BB0;margin-bottom:4px;">
                        <span>Occupancy</span>
                        <span>{occupancy}%</span>
                    </div>
                    <div style="height:5px;background:#F0F4F8;border-radius:3px;">
                        <div style="height:5px;border-radius:3px;
                                    background:{bar_color};width:{occupancy}%;"></div>
                    </div>
                </div>
                <div style="display:flex;justify-content:space-between;
                            font-size:12px;color:#8A9BB0;">
                    <span>👨‍⚕️ Doctors on duty</span>
                    <span>📞 {phone}</span>
                </div>
            </div>
        </div>""",
        unsafe_allow_html=True
    )

    if is_full:
        st.button(
            "🔴 Hospital Full",
            key=f"book_{hospital['id']}",
            disabled=True,
            use_container_width=True
        )
    else:
        if st.button(
            "Book a Bed →",
            key=f"book_{hospital['id']}",
            type="primary",
            use_container_width=True
        ):
            st.session_state.booking_hospital   = hospital
            st.session_state.show_booking_modal = True
            st.rerun()