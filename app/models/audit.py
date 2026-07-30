from datetime import datetime

from pydantic import BaseModel

from .enums import Decision


class AuditLog(BaseModel):

    request_id: str

    user: str

    tool: str

    matched_rule: str | None = None

    decision: Decision

    reason: str

    timestamp: datetime

    execution_time_ms: float