import logging
from fastapi import APIRouter, Depends, BackgroundTasks, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user, get_current_user_optional
from app.schemas.submission import SubmissionCreate, SubmissionResponse, SubmissionDetailResponse
from app.services.submission_service import create_submission, get_submission, list_submissions, delete_submission

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("", status_code=201, response_model=SubmissionResponse)
async def create(
    req: SubmissionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    submission = create_submission(db, req.github_url, req.submitter_email, user_id)
    from app.tasks.roast_task import process_roast
    background_tasks.add_task(process_roast, submission.id)
    return submission


@router.get("", response_model=list[SubmissionResponse])
async def list_my(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return list_submissions(db, current_user.id, skip, limit)


@router.get("/{submission_id}", response_model=SubmissionDetailResponse)
async def get_one(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_optional),
):
    submission = get_submission(db, submission_id)
    # Allow access only to the owning authenticated user, or to anonymous submissions
    # whose owner slot is NULL (anonymous). Prevents email/roast data enumeration.
    if submission.user_id is not None:
        if current_user is None or current_user.id != submission.user_id:
            raise HTTPException(status_code=403, detail="Access denied")
    return submission


@router.delete("/{submission_id}", status_code=204)
async def delete(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    delete_submission(db, submission_id, current_user.id)


@router.post("/{submission_id}/upload", response_model=SubmissionResponse)
async def upload_file(
    submission_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    import os
    import uuid
    from pathlib import Path
    from app.models.uploaded_file import UploadedFile
    from app.services.submission_service import get_submission as get_sub

    submission = get_sub(db, submission_id)

    # Authorization: only the owning user may upload files to a submission.
    if submission.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Sanitize filename to prevent path traversal attacks.
    # Use only the final filename component and strip any path separators.
    original_name = Path(file.filename or "upload").name
    # Replace any remaining dangerous characters and limit length.
    safe_name = "".join(c for c in original_name if c.isalnum() or c in (".", "-", "_"))[:128] or "upload"
    # Prepend a UUID so filenames are unique and unpredictable.
    unique_filename = f"{uuid.uuid4().hex}_{safe_name}"

    upload_dir = os.path.abspath("uploads")
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{submission_id}_{unique_filename}")

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    uploaded = UploadedFile(
        submission_id=submission_id,
        filename=safe_name,
        file_path=file_path,
        file_size=len(content),
    )
    db.add(uploaded)
    db.commit()
    return submission
