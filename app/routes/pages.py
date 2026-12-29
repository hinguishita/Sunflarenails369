from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.config import BRAND, PORTFOLIO, SERVICES, settings

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def page(request: Request, name: str, active: str):
    return templates.TemplateResponse(request, name, {
        "brand": BRAND, "services": SERVICES, "portfolio": PORTFOLIO,
        "wa_number": settings.public_whatsapp_number, "active": active})


@router.get("/")
def home(request: Request):
    return page(request, "index.html", "home")


@router.get("/work")
def work(request: Request):
    return page(request, "work.html", "work")


@router.get("/book")
def book(request: Request):
    return page(request, "book.html", "book")
