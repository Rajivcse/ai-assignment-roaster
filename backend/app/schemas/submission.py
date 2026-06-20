import re
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, field_validator

GITHUB_URL_PATTERN = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/?$")


class SubmissionCreate(BaseModel):
    github_url: str
    submitter_email: EmailStr

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, v: str) -> str:
        if not GITHUB_URL_PATTERN.match(v.rstrip("/")):
            raise ValueError("Must be a valid GitHub repository URL (https://github.com/owner/repo)")
        return v.rstrip("/")


class SubmissionResponse(BaseModel):
    id: int
    user_id: int | None
    github_url: str
    submitter_email: str
    status: str
    created_at: datetime
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class RoastResponse(BaseModel):
    id: int
    submission_id: int
    content: str
    model_used: str
    tokens_used: int
    generated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class SubmissionDetailResponse(SubmissionResponse):
    roast: RoastResponse | None = None
