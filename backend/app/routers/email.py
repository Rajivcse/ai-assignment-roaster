import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_admin
from app.models.submission import Submission, SubmissionStatus
from app.models.email_log import EmailLog, EmailStatus

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/email", tags=["email"])


@router.post("/resend/{submission_id}")
async def resend_roast(
    submission_id: int,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission or submission.status != SubmissionStatus.completed:
        raise HTTPException(400, "Submission not complete or not found")
    if not submission.roast:
        raise HTTPException(400, "No roast to send")

    from app.services.email_service import send_roast_email
    success = await send_roast_email(submission.submitter_email, submission.roast.content, submission.github_url)

    log = EmailLog(
        submission_id=submission_id,
        recipient_email=submission.submitter_email,
        status=EmailStatus.sent if success else EmailStatus.failed,
        error_message=None if success else "Manual resend failed",
    )
    db.add(log)
    db.commit()
    return {"success": success}
