from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.tool_result import ToolResult


class DispatchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    request_id: str
    tool: str
    decision: str
    executed: bool
    success: bool
    message: str
    matched_rules: list[str] = Field(default_factory=list)
    result: ToolResult | None = None
    metadata: dict[str, Any] | None = None