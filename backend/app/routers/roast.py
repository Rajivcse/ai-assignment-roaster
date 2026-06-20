import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_admin
from app.models.roast import Roast
from app.schemas.roast import RoastResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/roast", tags=["roast"])


@router.get("/{submission_id}", response_model=RoastResponse)
async def get_roast(submission_id: int, db: Session = Depends(get_db)):
    roast = db.query(Roast).filter(Roast.submission_id == submission_id).first()
    if not roast:
        raise HTTPException(404, "Roast not found — it may still be generating")
    return roast


@router.post("/generate/{submission_id}", response_model=RoastResponse)
async def trigger_generate(
    submission_id: int,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    from app.models.submission import Submission
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(404, "Submission not found")
    from app.tasks.roast_task import process_roast
    import asyncio
    asyncio.create_task(process_roast(submission_id))
    return {"message": "Roast generation triggered"}
