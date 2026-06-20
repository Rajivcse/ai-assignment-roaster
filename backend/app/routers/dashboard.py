import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models.submission import Submission, SubmissionStatus

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total = db.query(Submission).filter(Submission.user_id == current_user.id).count()
    completed = db.query(Submission).filter(
        Submission.user_id == current_user.id,
        Submission.status == SubmissionStatus.completed,
    ).count()
    failed = db.query(Submission).filter(
        Submission.user_id == current_user.id,
        Submission.status == SubmissionStatus.failed,
    ).count()
    recent = (
        db.query(Submission)
        .filter(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.desc())
        .limit(5)
        .all()
    )
    return {
        "total_submissions": total,
        "completed_roasts": completed,
        "failed_submissions": failed,
        "success_rate": round((completed / total * 100) if total > 0 else 0, 1),
        "recent_submissions": [
            {"id": s.id, "github_url": s.github_url, "status": s.status.value, "created_at": s.created_at.isoformat()}
            for s in recent
        ],
    }
