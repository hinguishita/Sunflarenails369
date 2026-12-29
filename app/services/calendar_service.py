import threading
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from zoneinfo import ZoneInfo

from google.oauth2 import service_account
from googleapiclient.discovery import build

from app.config import CLOSE_HOUR, OPEN_HOUR, SERVICES, SLOT_TIMES, settings

SCOPES = ["https://www.googleapis.com/auth/calendar"]
TZ = ZoneInfo(settings.timezone)
_lock = threading.Lock()   # stops two people grabbing one slot at the same moment


class SlotTaken(Exception):
    pass


@lru_cache
def _credentials():
    return service_account.Credentials.from_service_account_file(
        settings.google_credentials_path, scopes=SCOPES)


def _client():
    # A new client per call: the Google client is not safe to share between threads.
    return build("calendar", "v3", credentials=_credentials(), cache_discovery=False)


def busy_times(day: date):
    """Ask Google which parts of this day are already taken."""
    start = datetime.combine(day, time(OPEN_HOUR), TZ)
    end = datetime.combine(day, time(CLOSE_HOUR), TZ)
    body = {"timeMin": start.isoformat(), "timeMax": end.isoformat(),
            "items": [{"id": settings.google_calendar_id}]}
    result = _client().freebusy().query(body=body).execute()
    calendar = result["calendars"][settings.google_calendar_id]
    if calendar.get("errors"):
        raise RuntimeError(f"Calendar not shared or wrong ID: {calendar['errors']}")
    return [(datetime.fromisoformat(b["start"].replace("Z", "+00:00")),
             datetime.fromisoformat(b["end"].replace("Z", "+00:00")))
            for b in calendar["busy"]]


def free_slots(day: date, service_key: str):
    """Times from SLOT_TIMES where the whole service fits."""
    length = timedelta(minutes=SERVICES[service_key]["minutes"])
    busy = busy_times(day)
    closing = datetime.combine(day, time(CLOSE_HOUR), TZ)
    now = datetime.now(TZ)
    free = []
    for hhmm in SLOT_TIMES:
        start = datetime.combine(day, time.fromisoformat(hhmm), TZ)
        end = start + length
        overlaps = any(start < b_end and end > b_start for b_start, b_end in busy)
        if start > now and end <= closing and not overlaps:
            free.append(hhmm)
    return free


def create_event(day: date, hhmm: str, service_key: str, name: str, phone: str):
    """Re-check the slot, then write it into the calendar."""
    service = SERVICES[service_key]
    with _lock:
        if hhmm not in free_slots(day, service_key):
            raise SlotTaken()
        start = datetime.combine(day, time.fromisoformat(hhmm), TZ)
        end = start + timedelta(minutes=service["minutes"])
        event = {
            "summary": f"{service['name']} - {name}",
            "description": f"Phone: {phone}",
            "start": {"dateTime": start.isoformat(), "timeZone": settings.timezone},
            "end": {"dateTime": end.isoformat(), "timeZone": settings.timezone},
        }
        created = _client().events().insert(
            calendarId=settings.google_calendar_id, body=event).execute()
    return created["id"], start.isoformat()
