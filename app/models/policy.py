from pydantic import BaseModel

from .enums import Decision


class PolicyCondition(BaseModel):

    records_gt: int | None = None

    external_domain: bool | None = None

    path_contains: str | None = None


class Policy(BaseModel):

    id: str

    action: str

    outcome: Decision

    condition: PolicyCondition

    description: str