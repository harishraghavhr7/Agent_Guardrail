from typing import Any

from pydantic import BaseModel, Field

from .enums import ToolType


class ToolCall(BaseModel):

    tool: ToolType

    user: str

    parameters: dict[str, Any]

    reason: str | None = None

    request_id: str

    timestamp: str

    dry_run: bool = False