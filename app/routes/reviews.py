from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from uuid import uuid4

from app.database import Review, SessionLocal
router = APIRouter(prefix="/api")


class ReviewRequest(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    text: str = Field(min_length=1, max_length=400)


@router.get("/reviews")
def list_reviews():
    with SessionLocal() as db:
        rows = db.query(Review).order_by(Review.id.desc()).limit(20).all()
        response = {"count": len(rows),
                    "reviews": [{"name": r.name, "text": r.text} for r in rows]}
        return JSONResponse(
            content=response,
            headers={"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"},
        )


@router.post("/reviews", status_code=201)
def add_review(data: ReviewRequest):
    with SessionLocal() as db:
        db.add(Review(phone=f"web-{uuid4()}", name=data.name, rating=0, text=data.text))
        db.commit()
    return {"message": "Thank you!"}
