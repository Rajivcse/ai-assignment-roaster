import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session, joinedload
from app.models.submission import Submission, SubmissionStatus
from app.exceptions import NotFoundError, RateLimitError, ForbiddenError
from app.config import settings

logger = logging.getLogger(__name__)


def check_rate_limit(db: Session, email: str) -> None:
    one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
    count = (
        db.query(Submission)
        .filter(
            Submission.submitter_email == email,
            Submission.created_at >= one_hour_ago,
        )
        .count()
    )
    if count >= settings.SUBMISSIONS_PER_EMAIL_PER_HOUR:
        raise RateLimitError(f"Max {settings.SUBMISSIONS_PER_EMAIL_PER_HOUR} submissions per email per hour")


def create_submission(db: Session, github_url: str, submitter_email: str, user_id: int | None = None) -> Submission:
    check_rate_limit(db, submitter_email)
    submission = Submission(
        github_url=github_url,
        submitter_email=submitter_email,
        user_id=user_id,
        status=SubmissionStatus.pending,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    logger.info("Submission created: %s for %s", submission.id, submitter_email)
    return submission


def get_submission(db: Session, submission_id: int) -> Submission:
    submission = (
        db.query(Submission)
        .options(joinedload(Submission.roast))
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise NotFoundError("Submission")
    return submission


def list_submissions(db: Session, user_id: int, skip: int = 0, limit: int = 20) -> list[Submission]:
    return (
        db.query(Submission)
        .filter(Submission.user_id == user_id)
        .order_by(Submission.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def delete_submission(db: Session, submission_id: int, user_id: int | None, is_admin: bool = False) -> None:
    submission = get_submission(db, submission_id)
    if not is_admin and submission.user_id != user_id:
        raise ForbiddenError("Cannot delete another user's submission")
    db.delete(submission)
    db.commit()
