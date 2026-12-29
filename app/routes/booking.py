import re
from datetime import date

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field

from app.config import SERVICES, SLOT_TIMES
from app.database import save_booking
from app.services import calendar_service as cal
from app.services import whatsapp_service as wa

router = APIRouter(prefix="/api")


class BookingRequest(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    phone: str
    service: str
    day: date
    time: str = Field(pattern=r"^\d{2}:\d{2}$")


def clean_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 10:          # Indian number without country code
        digits = "91" + digits
    if not 11 <= len(digits) <= 15:
        raise HTTPException(422, "Please enter a valid phone number.")
    return digits


@router.get("/slots")
def slots(date: date, service: str):
    if service not in SERVICES:
        raise HTTPException(404, "Unknown service.")
    return {"slots": cal.free_slots(date, service), "all": SLOT_TIMES}


@router.post("/bookings", status_code=201)
def create(data: BookingRequest, tasks: BackgroundTasks):
    if data.service not in SERVICES:
        raise HTTPException(404, "Unknown service.")
    phone = clean_phone(data.phone)
    try:
        event_id, start = cal.create_event(data.day, data.time, data.service, data.name, phone)
    except cal.SlotTaken:
        raise HTTPException(409, "That slot was just taken. Please choose another.")
    service = SERVICES[data.service]["name"]
    save_booking(data.name, phone, service, start, event_id)
    # Sent after the response, so a WhatsApp problem never breaks the booking.
    tasks.add_task(wa.send_confirmation, phone, data.name, service,
                   data.day.strftime("%d %b %Y"), data.time)
    return {"message": f"Booked {service} on {data.day} at {data.time}."}
