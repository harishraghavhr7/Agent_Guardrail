from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    request_id: str
    user: str | None = None
    tool: str | None = None
    decision: str | None = None
    matched_rule: str | None = None
    reason: str | None = None
    execution_time_ms: float | None = None
    timestamp: datetime | None = None