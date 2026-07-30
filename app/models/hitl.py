from datetime import datetime

from pydantic import BaseModel


class HITLRequest(BaseModel):

    id: str

    request_id: str

    approver: str | None = None

    status: str = "PENDING"

    created_at: datetime