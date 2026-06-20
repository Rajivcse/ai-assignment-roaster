from datetime import datetime
from pydantic import BaseModel, ConfigDict


class RoastResponse(BaseModel):
    id: int
    submission_id: int
    content: str
    model_used: str
    tokens_used: int
    generated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
