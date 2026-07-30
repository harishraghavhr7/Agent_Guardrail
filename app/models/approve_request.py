from pydantic import BaseModel


class ApproveRequest(BaseModel):
    approved_by: str