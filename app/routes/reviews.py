from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import func
from uuid import uuid4

from app.database import Review, SessionLocal
router = APIRouter(prefix="/api")


class ReviewRequest(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    rating: int = Field(ge=1, le=5)
    text: str = Field(min_length=1, max_length=400)


@router.get("/reviews")
def list_reviews():
    with SessionLocal() as db:
        rows = db.query(Review).order_by(Review.id.desc()).limit(20).all()
        count, average = db.query(func.count(Review.id), func.avg(Review.rating)).one()
        response = {"count": count, "average": average or 0,
                    "reviews": [{"name": r.name, "rating": r.rating, "text": r.text} for r in rows]}
        return JSONResponse(
            content=response,
            headers={"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"},
        )


@router.post("/reviews", status_code=201)
def add_review(data: ReviewRequest):
    with SessionLocal() as db:
        db.add(Review(phone=f"web-{uuid4()}", name=data.name, rating=data.rating, text=data.text))
        db.commit()
    return {"message": "Thank you!"}
