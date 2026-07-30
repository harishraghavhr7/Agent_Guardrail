from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models import (
    AuditResponse,
    DispatchResponse,
    ToolCall,
    ConfidentialAccessResponse,
)
from app.services.audit_service import AuditService
from app.services.guardrail_service import GuardrailService
from app.services.confidential_access_service import ConfidentialAccessService


router = APIRouter()
confidential_service = ConfidentialAccessService()
guardrail_service = GuardrailService()
audit_service = AuditService()


@router.get("/")
def home():
    return {"service": "Action Guardrail", "status": "running"}


@router.get("/health")
def health():
    return {"status": "healthy"}


@router.post("/evaluate", response_model=DispatchResponse)
def evaluate(tool_call: ToolCall, db: Session = Depends(get_db)):
    return guardrail_service.evaluate(db=db, tool_call=tool_call)


@router.get("/audit", response_model=list[AuditResponse])
def get_audit_logs(db: Session = Depends(get_db)):
    return audit_service.get_logs(db)


@router.get(
    "/confidential-access",
    response_model=list[ConfidentialAccessResponse],
)
def get_confidential_access_logs(
    db: Session = Depends(get_db),
):

    return confidential_service.get_all_logs(db)