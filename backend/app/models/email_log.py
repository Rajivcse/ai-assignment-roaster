import enum
from sqlalchemy import Column, Integer, String, Enum, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin


class EmailStatus(enum.Enum):
    sent = "sent"
    failed = "failed"


class EmailLog(Base, TimestampMixin):
    __tablename__ = "email_logs"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False, index=True)
    recipient_email = Column(String(255), nullable=False)
    status = Column(Enum(EmailStatus), nullable=False)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)

    submission = relationship("Submission", back_populates="email_logs")
