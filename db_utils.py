from config import supabase
from datetime import datetime
from typing import Optional

# ─── HOSPITALS ────────────────────────────────────────────────────────────────

def get_all_hospitals():
    try:
        res = supabase.table("hospitals").select("*").execute()
        return res.data or []
    except Exception as e:
        print(f"Error fetching hospitals: {e}")
        return []

def get_hospital_by_id(hospital_id: str):
    try:
        res = supabase.table("hospitals").select("*").eq("id", hospital_id).single().execute()
        return res.data
    except Exception as e:
        print(f"Error fetching hospital: {e}")
        return None

def register_hospital(name, address, lat, lng, phone):
    try:
        payload = {
            "name": name,
            "address": address,
            "latitude": lat,
            "longitude": lng,
            "phone": phone
        }
        res = supabase.table("hospitals").insert(payload).execute()
        return res.data[0] if res.data else None
    except Exception as e:
        print(f"Error registering hospital: {e}")
        return None

# ─── WARDS ────────────────────────────────────────────────────────────────────

def get_wards_by_hospital(hospital_id: str):
    try:
        res = supabase.table("wards").select("*").eq("hospital_id", hospital_id).execute()
        return res.data or []
    except Exception as e:
        print(f"Error fetching wards: {e}")
        return []

def create_ward(hospital_id, name, ward_type, total_beds):
    try:
        payload = {
            "hospital_id": hospital_id,
            "name": name,
            "ward_type": ward_type,
            "total_beds": total_beds
        }
        res = supabase.table("wards").insert(payload).execute()
        return res.data[0] if res.data else None
    except Exception as e:
        print(f"Error creating ward: {e}")
        return None

# ─── BEDS ─────────────────────────────────────────────────────────────────────

def get_beds_by_hospital(hospital_id: str):
    try:
        res = (supabase.table("beds")
               .select("*, wards(name, ward_type)")
               .eq("hospital_id", hospital_id)
               .order("bed_number")
               .execute())
        return res.data or []
    except Exception as e:
        print(f"Error fetching beds: {e}")
        return []

def get_beds_by_ward(ward_id: str):
    try:
        res = supabase.table("beds").select("*").eq("ward_id", ward_id).order("bed_number").execute()
        return res.data or []
    except Exception as e:
        print(f"Error fetching beds by ward: {e}")
        return []

def update_bed_status(bed_id: str, new_status: str, updated_by: str = "system"):
    try:
        payload = {
            "status": new_status,
            "last_updated": datetime.utcnow().isoformat(),
            "updated_by": updated_by
        }
        res = supabase.table("beds").update(payload).eq("id", bed_id).execute()
        return res.data[0] if res.data else {}
    except Exception as e:
        print(f"Error updating bed status: {e}")
        return {}

def bulk_create_beds(hospital_id, ward_id, prefix, count):
    try:
        beds = [
            {
                "hospital_id": hospital_id,
                "ward_id": ward_id,
                "bed_number": f"{prefix}-{str(i).zfill(2)}",
                "status": "available"
            }
            for i in range(1, count + 1)
        ]
        res = supabase.table("beds").insert(beds).execute()
        return res.data or []
    except Exception as e:
        print(f"Error creating beds: {e}")
        return []

def get_first_available_bed(hospital_id: str, ward_id: Optional[str] = None):
    try:
        query = (supabase.table("beds")
                 .select("*")
                 .eq("hospital_id", hospital_id)
                 .eq("status", "available"))
        if ward_id:
            query = query.eq("ward_id", ward_id)
        res = query.limit(1).execute()
        return res.data[0] if res.data else None
    except Exception as e:
        print(f"Error fetching available bed: {e}")
        return None

# ─── PATIENTS ─────────────────────────────────────────────────────────────────

def create_patient_booking(name, mobile, hospital_id, ward_id=None, urgency="normal", notes=""):
    try:
        payload = {
            "name": name,
            "mobile": mobile,
            "hospital_id": hospital_id,
            "ward_id": ward_id,
            "urgency": urgency,
            "status": "waiting",
            "notes": notes,
            "booking_time": datetime.utcnow().isoformat()
        }
        res = supabase.table("patients").insert(payload).execute()
        return res.data[0] if res.data else None
    except Exception as e:
        print(f"Error creating booking: {e}")
        return None

def get_queue_by_hospital(hospital_id: str):
    try:
        res = (supabase.table("patients")
               .select("*")
               .eq("hospital_id", hospital_id)
               .eq("status", "waiting")
               .order("booking_time", desc=False)
               .execute())
        return res.data or []
    except Exception as e:
        print(f"Error fetching queue: {e}")
        return []

def admit_patient(patient_id: str, bed_id: str):
    try:
        now = datetime.utcnow().isoformat()
        supabase.table("patients").update({
            "status": "admitted",
            "bed_id": bed_id,
            "admit_time": now
        }).eq("id", patient_id).execute()
        update_bed_status(bed_id, "occupied", updated_by="doctor")
        return get_patient_by_id(patient_id)
    except Exception as e:
        print(f"Error admitting patient: {e}")
        return None

def complete_patient(patient_id: str):
    try:
        now = datetime.utcnow().isoformat()
        patient = get_patient_by_id(patient_id)
        supabase.table("patients").update({
            "status": "completed",
            "complete_time": now
        }).eq("id", patient_id).execute()
        if patient and patient.get("bed_id"):
            update_bed_status(patient["bed_id"], "cleaning", updated_by="doctor")
        return True
    except Exception as e:
        print(f"Error completing patient: {e}")
        return False

def get_patient_by_id(patient_id: str):
    try:
        res = supabase.table("patients").select("*").eq("id", patient_id).single().execute()
        return res.data
    except Exception as e:
        print(f"Error fetching patient: {e}")
        return None

def update_patient_notes(patient_id: str, notes: str):
    try:
        supabase.table("patients").update({"notes": notes}).eq("id", patient_id).execute()
        return True
    except Exception as e:
        print(f"Error updating notes: {e}")
        return False

def check_existing_booking(mobile: str, hospital_id: str):
    try:
        res = (supabase.table("patients")
               .select("*")
               .eq("mobile", mobile)
               .eq("hospital_id", hospital_id)
               .eq("status", "waiting")
               .execute())
        return res.data[0] if res.data else None
    except Exception as e:
        print(f"Error checking existing booking: {e}")
        return None

# ─── ALERTS ───────────────────────────────────────────────────────────────────

def create_alert(hospital_id, triggered_by, alert_type, message=""):
    try:
        payload = {
            "hospital_id": hospital_id,
            "triggered_by": triggered_by,
            "alert_type": alert_type,
            "message": message
        }
        res = supabase.table("alerts").insert(payload).execute()
        return res.data[0] if res.data else None
    except Exception as e:
        print(f"Error creating alert: {e}")
        return None

def get_active_alerts(hospital_id: str):
    try:
        res = (supabase.table("alerts")
               .select("*")
               .eq("hospital_id", hospital_id)
               .eq("is_resolved", False)
               .order("created_at", desc=True)
               .execute())
        return res.data or []
    except Exception as e:
        print(f"Error fetching alerts: {e}")
        return []

def resolve_alert(alert_id: str):
    try:
        supabase.table("alerts").update({"is_resolved": True}).eq("id", alert_id).execute()
        return True
    except Exception as e:
        print(f"Error resolving alert: {e}")
        return False