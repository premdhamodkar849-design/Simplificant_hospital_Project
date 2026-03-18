import qrcode
import json
import io
import base64
import re
from config import MINUTES_PER_PATIENT

# ─── ETA & QUEUE ──────────────────────────────────────────────────────────────

def calculate_eta(waiting_count: int) -> str:
    total_minutes = waiting_count * MINUTES_PER_PATIENT
    if total_minutes == 0:
        return "Ready Now"
    elif total_minutes < 60:
        return f"{total_minutes} min wait"
    else:
        hours = total_minutes // 60
        mins = total_minutes % 60
        return f"{hours}h {mins}m wait"

def calculate_queue_position(patient_id: str, queue: list) -> int:
    for i, p in enumerate(queue):
        if p["id"] == patient_id:
            return i + 1
    return -1

def sort_queue(queue: list) -> list:
    priority_map = {"emergency": 3, "urgent": 2, "normal": 1}
    return sorted(queue, key=lambda p: (
        -priority_map.get(p["urgency"], 1),
        p["booking_time"]
    ))

# ─── BADGE & COLOR LOGIC ──────────────────────────────────────────────────────

def get_bed_badge_config(available: int, total: int) -> dict:
    if available == 0:
        return {
            "color": "#C0392B",
            "bg": "#FDECEA",
            "text": "No Beds Available",
            "icon": "🔴"
        }
    elif available <= 3:
        return {
            "color": "#F39C12",
            "bg": "#FEF9E7",
            "text": f"{available} Beds Left!",
            "icon": "🟠"
        }
    elif available <= 10:
        return {
            "color": "#F1C40F",
            "bg": "#FFFDE7",
            "text": f"{available} Beds Available",
            "icon": "🟡"
        }
    else:
        return {
            "color": "#2ECC71",
            "bg": "#EAFAF1",
            "text": f"{available} Beds Available",
            "icon": "🟢"
        }

def get_urgency_config(urgency: str) -> dict:
    configs = {
        "emergency": {
            "color": "#C0392B",
            "bg": "#FDECEA",
            "label": "🚨 EMERGENCY",
            "priority": 3,
            "border": "2px solid #C0392B"
        },
        "urgent": {
            "color": "#F39C12",
            "bg": "#FEF9E7",
            "label": "⚡ URGENT",
            "priority": 2,
            "border": "2px solid #F39C12"
        },
        "normal": {
            "color": "#2ECC71",
            "bg": "#EAFAF1",
            "label": "✅ NORMAL",
            "priority": 1,
            "border": "1px solid #E0E0E0"
        },
    }
    return configs.get(urgency, configs["normal"])

# ─── TOKEN & QR ───────────────────────────────────────────────────────────────

def format_token(token_number: int) -> str:
    return f"T-{str(token_number).zfill(3)}"

def generate_qr_payload(patient: dict) -> str:
    payload = {
        "token": format_token(patient["token_number"]),
        "patient_id": patient["id"],
        "name": patient["name"],
        "hospital_id": patient["hospital_id"],
        "booked_at": patient["booking_time"],
        "system": "SIMPLIFICANT"
    }
    return json.dumps(payload)

def generate_qr_image_base64(qr_data: str) -> str:
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#2C3E50", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()

# ─── VALIDATION ───────────────────────────────────────────────────────────────

def validate_mobile(mobile: str) -> bool:
    pattern = r'^\+?[0-9]{10,13}$'
    return bool(re.match(pattern, mobile.strip()))

def validate_name(name: str) -> bool:
    return len(name.strip()) >= 2

# ─── DISTANCE ─────────────────────────────────────────────────────────────────

def get_distance_km(lat1, lon1, lat2, lon2) -> float:
    from math import radians, cos, sin, asin, sqrt
    R = 6371
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return round(2 * R * asin(sqrt(a)), 1)

def format_distance(km: float) -> str:
    if km < 1:
        return f"{int(km * 1000)} m away"
    return f"{km} km away"

# ─── TIME FORMATTING ──────────────────────────────────────────────────────────

def format_booking_time(booking_time: str) -> str:
    from dateutil import parser
    try:
        dt = parser.parse(booking_time)
        return dt.strftime("%d %b %Y, %I:%M %p")
    except:
        return booking_time