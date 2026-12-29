import logging

import httpx

from app.config import settings

log = logging.getLogger(__name__)


def _send(payload: dict) -> bool:
    url = (f"https://graph.facebook.com/{settings.whatsapp_api_version}/"
           f"{settings.whatsapp_phone_number_id}/messages")
    headers = {"Authorization": f"Bearer {settings.whatsapp_access_token}"}
    try:
        r = httpx.post(url, json={"messaging_product": "whatsapp", **payload},
                       headers=headers, timeout=15)
    except httpx.HTTPError as error:
        log.error("WhatsApp unreachable: %s", error)
        return False
    if r.is_error:
        log.error("WhatsApp refused: %s", r.text)
    return r.is_success


def send_text(to: str, text: str):
    return _send({"to": to, "type": "text", "text": {"body": text}})


def send_buttons(to: str, text: str, buttons: list):
    """buttons = [(id, title)], maximum 3, title maximum 20 characters."""
    return _send({"to": to, "type": "interactive", "interactive": {
        "type": "button",
        "body": {"text": text},
        "action": {"buttons": [{"type": "reply", "reply": {"id": i, "title": t}}
                               for i, t in buttons]}}})


def send_list(to: str, text: str, label: str, rows: list):
    """rows = [(id, title)], maximum 10, title maximum 24 characters."""
    return _send({"to": to, "type": "interactive", "interactive": {
        "type": "list",
        "body": {"text": text},
        "action": {"button": label, "sections": [
            {"title": label, "rows": [{"id": i, "title": t} for i, t in rows]}]}}})


def send_confirmation(to: str, name: str, service: str, day: str, at: str):
    """Uses an approved template, so it works even outside the 24-hour window."""
    params = [{"type": "text", "text": v} for v in (name, service, day, at)]
    return _send({"to": to, "type": "template", "template": {
        "name": "booking_confirmed",
        "language": {"code": "en"},
        "components": [{"type": "body", "parameters": params}]}})
