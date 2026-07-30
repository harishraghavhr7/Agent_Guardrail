from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HITLResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    request_id: str
    user: str
    tool: str
    payload: str
    status: str

    created_at: datetime
    approved_at: datetime | None = None