import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_admin
from app.models.user import User
from app.models.submission import Submission
from app.services.admin_service import get_platform_stats
from app.schemas.auth import UserResponse
from app.schemas.submission import SubmissionResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
async def admin_stats(db: Session = Depends(get_db), _=Depends(require_admin)):
    return get_platform_stats(db)


@router.get("/users", response_model=list[UserResponse])
async def list_users(skip: int = 0, limit: int = 50, db: Session = Depends(get_db), _=Depends(require_admin)):
    return db.query(User).offset(skip).limit(limit).all()


@router.put("/users/{user_id}")
async def update_user(user_id: int, is_active: bool | None = None, db: Session = Depends(get_db), _=Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(404, "User not found")
    if is_active is not None:
        user.is_active = is_active
    db.commit()
    return {"message": "User updated"}


@router.get("/submissions", response_model=list[SubmissionResponse])
async def list_all_submissions(skip: int = 0, limit: int = 50, status: str | None = None, db: Session = Depends(get_db), _=Depends(require_admin)):
    q = db.query(Submission)
    if status:
        from app.models.submission import SubmissionStatus
        q = q.filter(Submission.status == SubmissionStatus[status])
    return q.order_by(Submission.created_at.desc()).offset(skip).limit(limit).all()
