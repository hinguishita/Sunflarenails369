import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.routes import booking, pages, reviews, whatsapp

logging.basicConfig(level=logging.INFO)
init_db()

app = FastAPI(title="SunFlare Nails")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(pages.router)
app.include_router(booking.router)
app.include_router(whatsapp.router)
app.include_router(reviews.router)
