import os
from supabase import create_client, Client
from dotenv import load_dotenv

# Explicitly point to the .env file location
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

MINUTES_PER_PATIENT     = 10
CRITICAL_BED_THRESHOLD  = 3
LOW_BED_THRESHOLD       = 10
REFRESH_INTERVAL        = 5

APP_NAME    = "SIMPLIFICANT"
APP_TAGLINE = "From Emergency to Admitted — In One Tap."
APP_ICON    = "🏥"

DEFAULT_LAT = 18.5204
DEFAULT_LON = 73.8567

