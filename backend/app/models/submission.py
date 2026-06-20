import enum
from sqlalchemy import Column, Integer, String, Enum, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin


class SubmissionStatus(enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class Submission(Base, TimestampMixin):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    github_url = Column(String(500), nullable=False)
    submitter_email = Column(String(255), nullable=False, index=True)
    status = Column(Enum(SubmissionStatus), default=SubmissionStatus.pending, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="submissions")
    roast = relationship("Roast", back_populates="submission", uselist=False, cascade="all, delete-orphan")
    uploaded_files = relationship("UploadedFile", back_populates="submission", cascade="all, delete-orphan")
    email_logs = relationship("EmailLog", back_populates="submission", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_submissions_email_status", "submitter_email", "status"),
    )
