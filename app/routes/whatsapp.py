import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.database import ProcessedMessage, SessionLocal
from app.services import bot_service

router = APIRouter(prefix="/webhook")
log = logging.getLogger(__name__)


@router.get("/whatsapp")
def verify(request: Request):
    q = request.query_params
    if (q.get("hub.mode") == "subscribe" and settings.whatsapp_verify_token
            and q.get("hub.verify_token") == settings.whatsapp_verify_token):
        return PlainTextResponse(q.get("hub.challenge", ""))
    raise HTTPException(403, "Verification failed")


def signature_ok(body: bytes, header: str) -> bool:
    if not settings.meta_app_secret:
        return False
    expected = "sha256=" + hmac.new(
        settings.meta_app_secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode(), header.encode())


def is_new(wamid: str) -> bool:
    with SessionLocal() as db:
        db.add(ProcessedMessage(wamid=wamid))
        try:
            db.commit()
        except IntegrityError:
            return False
    return True


def process(message: dict, name: str):
    kind = message.get("type")
    if kind == "text":
        choice = message["text"]["body"].lower()
    elif kind == "interactive":
        inter = message["interactive"]
        choice = inter[inter["type"]]["id"]
    else:
        choice = ""
    try:
        bot_service.handle(message["from"], name, choice)
    except Exception:
        log.exception("Bot failed")


@router.post("/whatsapp")
async def receive(request: Request, tasks: BackgroundTasks):
    body = await request.body()
    if not signature_ok(body, request.headers.get("X-Hub-Signature-256", "")):
        raise HTTPException(403, "Bad signature")
    for entry in json.loads(body).get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            names = {c.get("wa_id"): c.get("profile", {}).get("name")
                     for c in value.get("contacts", [])}
            for message in value.get("messages", []):
                if is_new(message["id"]):
                    tasks.add_task(process, message,
                                   names.get(message.get("from")) or "WhatsApp customer")
    return {"status": "ok"}     # answer Meta fast; the reply is sent afterwards
