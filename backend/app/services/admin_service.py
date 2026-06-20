import logging
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.submission import Submission, SubmissionStatus
from app.models.roast import Roast
from app.models.email_log import EmailLog

logger = logging.getLogger(__name__)


def get_platform_stats(db: Session) -> dict:
    return {
        "total_users": db.query(User).count(),
        "total_submissions": db.query(Submission).count(),
        "completed_roasts": db.query(Submission).filter(Submission.status == SubmissionStatus.completed).count(),
        "failed_submissions": db.query(Submission).filter(Submission.status == SubmissionStatus.failed).count(),
        "total_roasts_generated": db.query(Roast).count(),
        "total_emails_sent": db.query(EmailLog).count(),
    }
