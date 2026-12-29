from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=args)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    service = Column(String, nullable=False)
    start = Column(String, nullable=False)          # e.g. 2027-01-05T11:00:00+05:30
    calendar_event_id = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class ProcessedMessage(Base):
    """WhatsApp message ids we already handled, so we never reply twice."""
    __tablename__ = "processed_messages"
    wamid = Column(String, primary_key=True)


class ChatState(Base):
    """Where each customer is in the chat booking conversation."""
    __tablename__ = "chat_state"
    phone = Column(String, primary_key=True)
    step = Column(String, default="start")
    service = Column(String)
    day = Column(String)


class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True)
    phone = Column(String, unique=True, nullable=False)   # one review per customer
    name = Column(String, nullable=False)
    rating = Column(Integer, nullable=False)
    text = Column(String, nullable=False)


def init_db():
    Base.metadata.create_all(engine)


def save_booking(name, phone, service, start, event_id):
    with SessionLocal() as db:
        db.add(Booking(name=name, phone=phone, service=service,
                       start=start, calendar_event_id=event_id))
        db.commit()
