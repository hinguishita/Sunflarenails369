from datetime import date, datetime, timedelta

from app.config import BRAND, SERVICES, settings
from app.database import ChatState, SessionLocal, save_booking
from app.services import calendar_service as cal
from app.services import whatsapp_service as wa

MENU = [("prices", "View Prices"), ("book", "Book Appointment"), ("owner", "Talk to Owner")]


def show_menu(phone):
    wa.send_buttons(phone, f"Hi! Welcome to {BRAND}. How can we help?", MENU)


def handle(phone: str, name: str, choice: str):
    """choice is the id of a tapped button/row, or the text the customer typed."""
    with SessionLocal() as db:
        state = db.get(ChatState, phone) or ChatState(phone=phone, step="start")
        reply(phone, name, choice.strip(), state)
        db.merge(state)
        db.commit()


def reply(phone, name, choice, state):
    if choice == "prices":
        lines = [f"{s['name']}: Rs {s['price']} ({s['minutes']} min)" for s in SERVICES.values()]
        wa.send_text(phone, "\n".join(lines))
        state.step = "start"

    elif choice == "owner":
        wa.send_text(phone, f"You can reach the owner on +{settings.owner_phone}.")
        state.step = "start"

    elif choice == "book":
        wa.send_list(phone, "Which service would you like?", "Services",
                     [(key, s["name"]) for key, s in SERVICES.items()])
        state.step = "service"

    elif state.step == "service" and choice in SERVICES:
        state.service = choice
        days = [date.today() + timedelta(days=i) for i in range(1, 8)]
        wa.send_list(phone, "Pick a day.", "Days",
                     [(d.isoformat(), d.strftime("%a %d %b")) for d in days])
        state.step = "day"

    elif state.step == "day":
        try:
            day = date.fromisoformat(choice)
        except ValueError:
            return show_menu_and_reset(phone, state)
        slots = cal.free_slots(day, state.service)
        if not slots:
            wa.send_text(phone, "That day is full. Please pick another day from the list.")
            return
        # A WhatsApp list holds 10 rows, so spread the choices across the day.
        step = max(1, -(-len(slots) // 10))
        state.day = day.isoformat()
        wa.send_list(phone, "Pick a time.", "Times", [(t, t) for t in slots[::step]])
        state.step = "time"

    elif state.step == "time":
        try:
            datetime.strptime(choice, "%H:%M")
            event_id, start = cal.create_event(
                date.fromisoformat(state.day), choice, state.service, name, phone)
        except ValueError:
            return show_menu_and_reset(phone, state)
        except cal.SlotTaken:
            wa.send_text(phone, "Sorry, that time was just taken. Send 'book' to choose again.")
            state.step = "start"
            return
        service = SERVICES[state.service]["name"]
        save_booking(name, phone, service, start, event_id)
        wa.send_text(phone, f"Booked! {service} on {state.day} at {choice}. See you soon.")
        state.step = "start"

    else:
        show_menu_and_reset(phone, state)


def show_menu_and_reset(phone, state):
    show_menu(phone)
    state.step = "start"
