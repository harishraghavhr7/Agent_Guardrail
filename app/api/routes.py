from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models import (
    ApproveRequest,
    AuditResponse,
    DispatchResponse,
    HITLResponse,
    ToolCall,
)
from app.services.audit_service import AuditService
from app.services.guardrail_service import GuardrailService
from app.services.hitl_service import HITLService
from app.database.database import get_db
from app.models import ToolCall
from app.models.audit_response import AuditResponse
from app.models.dispatch_response import DispatchResponse
from app.services.audit_service import AuditService
from app.services.guardrail_service import GuardrailService

router = APIRouter()

guardrail_service = GuardrailService()
audit_service = AuditService()
hitl_service = HITLService()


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
    "/pending",
    response_model=list[HITLResponse]
)
def get_pending_requests(
    db: Session = Depends(get_db)
):
    return hitl_service.get_pending_requests(db)


@router.post("/approve/{request_id}")
def approve_request(
    request_id: str,
    approval: ApproveRequest,
    db: Session = Depends(get_db),
):
    try:
        result = hitl_service.approve_request(
            db=db,
            request_id=request_id,
        )

        return {
            "approved_by": approval.approved_by,
            "result": result,
        }

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )