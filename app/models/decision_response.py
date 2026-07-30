from pydantic import BaseModel, ConfigDict

from app.models.enums import Decision


class DecisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    decision: Decision

    matched_rules: list[str]

    reason: str