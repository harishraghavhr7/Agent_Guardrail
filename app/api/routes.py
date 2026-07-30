from fastapi import APIRouter

from app.engine.policy_engine import PolicyEngine
from app.models import ToolCall
from app.services.policy_service import PolicyService

router = APIRouter()

policy_service = PolicyService()
engine = PolicyEngine(policy_service)


@router.get("/")
def home():
    return {
        "service": "Action Guardrail",
        "status": "running"
    }


@router.get("/rules")
def rules():
    return policy_service.get_all()


@router.get("/health")
def health():
    return {
        "status": "healthy"
    }


@router.post("/test")
def test(tool_call: ToolCall):
    matches = engine.evaluate(tool_call)
    return matches