from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Every value here can be overridden by the .env file."""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    google_calendar_id: str = ""
    google_credentials_path: str = "credentials.json"
    timezone: str = "Asia/Kolkata"

    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_verify_token: str = ""
    meta_app_secret: str = ""
    whatsapp_api_version: str = "v24.0"
    owner_phone: str = "919326148585"
    public_whatsapp_number: str = "919326148585"   # used by the website buttons

    database_url: str = "sqlite:///./flare_nails.db"


settings = Settings()

BRAND = "Sunflare Nails"
OPEN_HOUR = 10    # salon opens 10:00
CLOSE_HOUR = 21   # last appointment must finish by 21:00
SLOT_TIMES = ["10:00", "11:30", "13:00", "14:30", "16:00", "17:30", "19:00"]

# Check these prices and durations before launch.
SERVICES = {
    "solar_gel":   {"name": "Solar Gel Extensions",   "category": "Solar Gel",   "price": 1900, "minutes": 90},
    "nail_art":    {"name": "Sunbeam Nail Art",       "category": "Nail Art",    "price": 1300, "minutes": 60},
    "french_tips": {"name": "Golden French Tips",     "category": "French Tips", "price": 1100, "minutes": 60},
    "bridal":      {"name": "Bridal Solstice Package", "category": "Bridal",     "price": 3600, "minutes": 120},
}

PORTFOLIO = [
    {"title": "Daisy Floral French", "service": "french_tips", "image": "/static/images/daisy-french-nails.jpg",
     "desc": "Soft pink nails with delicate hand-painted daisy accents."},
    {"title": "Blue Bow French", "service": "french_tips", "image": "/static/images/blue-bow-french.jpg",
     "desc": "Clean French tips with elegant blue bow nail art."},
    {"title": "Pink French Details", "service": "french_tips", "image": "/static/images/pink-french-nails.jpg",
     "desc": "Pink French tips decorated with a glossy accent finish."},
    {"title": "Heart Toe Nail Art", "service": "nail_art", "image": "/static/images/white-heart-toe-nails.jpg",
     "desc": "Fresh white pedicure with tiny chocolate heart details."},
    {"title": "Berry Accent Nails", "service": "nail_art", "image": "/static/images/berry-sparkle-nails.jpg",
     "desc": "Neutral nails paired with berry tones and fine sparkle."},
    {"title": "Pink Floral French", "service": "french_tips", "image": "/static/images/pink-floral-french.png",
     "desc": "Pink French manicure with statement floral nail art."},
    {"title": "Burgundy Marble Set", "service": "nail_art", "image": "/static/images/burgundy-marble-nails.png",
     "desc": "Rich burgundy marble nails accented with gold linework."},
    {"title": "Pink Sparkle French", "service": "french_tips", "image": "/static/images/pink-sparkle-french.png",
     "desc": "Pink French tips finished with silver sparkle details."},
]
