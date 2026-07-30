from datetime import datetime
from pydantic import BaseModel


class ConfidentialAccessResponse(BaseModel):

    id: int

    request_id: str

    user: str

    tool: str

    file_path: str

    decision: str | None

    status: str

    timestamp: datetime

    class Config:
        from_attributes = True