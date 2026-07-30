from typing import Any

from pydantic import BaseModel, ConfigDict


class ToolResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    tool: str
    success: bool
    message: str
    data: dict[str, Any] | None = None