from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models import (
    AuditResponse,
    DispatchResponse,
    ToolCall,
    ConfidentialAccessResponse,
    HITLResponse,
)
from app.services.audit_service import AuditService
from app.services.guardrail_service import GuardrailService
from app.services.confidential_access_service import ConfidentialAccessService
from app.services.hitl_service import HITLService


router = APIRouter()
confidential_service = ConfidentialAccessService()
guardrail_service = GuardrailService()
audit_service = AuditService()
hitl_service = HITLService()


@router.get("/")
def home():
    return {"service": "Action Guardrail", "status": "running"}


@router.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy"}
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(e)}",
        )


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


from fastapi.responses import FileResponse

@router.get("/dashboard", response_class=FileResponse)
def get_dashboard():
    return FileResponse("static/index.html")


@router.get(
    "/hitl-requests",
    response_model=list[HITLResponse],
)
def get_hitl_requests(
    db: Session = Depends(get_db),
):
    return hitl_service.get_pending_requests(db)