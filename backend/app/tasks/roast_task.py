import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.submission import Submission, SubmissionStatus

logger = logging.getLogger(__name__)


async def process_roast(submission_id: int) -> None:
    db: Session = SessionLocal()
    try:
        submission = db.query(Submission).filter(Submission.id == submission_id).first()
        if not submission:
            logger.error("Submission %s not found for roast processing", submission_id)
            return

        submission.status = SubmissionStatus.processing
        db.commit()

        from app.services.github_service import fetch_repo_contents
        code_contents = await fetch_repo_contents(submission.github_url)

        from app.services.roast_service import generate_roast
        roast = await generate_roast(db, submission_id, submission.github_url, code_contents)

        submission.status = SubmissionStatus.completed
        submission.completed_at = datetime.now(timezone.utc)
        db.commit()

        from app.services.email_service import send_roast_email
        await send_roast_email(submission.submitter_email, roast.content, submission.github_url)

    except Exception as e:
        logger.exception("Roast processing failed for submission %s: %s", submission_id, e)
        if db:
            submission = db.query(Submission).filter(Submission.id == submission_id).first()
            if submission:
                submission.status = SubmissionStatus.failed
                db.commit()
    finally:
        db.close()
