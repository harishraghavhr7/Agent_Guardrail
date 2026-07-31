from dotenv import load_dotenv
load_dotenv()

from fastapi import APIRouter, Depends, HTTPException, Request
from app.sdk.guardrail_sdk import GuardrailException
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
def home(request: Request):
    accept = request.headers.get("accept", "")
    if "text/html" in accept:
        from fastapi.responses import FileResponse
        return FileResponse("static/index.html")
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


from pydantic import BaseModel

class ChatMessage(BaseModel):
    role: str
    content: str

class AgentRequest(BaseModel):
    history: list[ChatMessage]

@router.post("/agent/run")
def run_agent_prompt(req: AgentRequest):
    import os
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="GROQ_API_KEY is not set in the server environment (.env file)."
        )
        
    try:
        from langchain_groq import ChatGroq
        from langchain.agents import create_agent
        from langchain_core.messages import HumanMessage, AIMessage
        
        # Import the tools list from playground_agent.py
        from playground_agent import tools
        
        llm = ChatGroq(model="llama-3.1-8b-instant", api_key=api_key, temperature=0.0)
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt="You are an AI Agent executor equipped with tools to help users. "
                          "You must choose the appropriate tool for their request. "
                          "If a tool call raises an error or is blocked by policy, explain this politely to the user "
                          "and tell them what policy or guardrail intercepted the call."
        )
        
        # Map history list to human/ai messages
        messages = []
        for msg in req.history:
            if msg.role == "user":
                messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                messages.append(AIMessage(content=msg.content))
        
        response = agent.invoke({"messages": messages})
        agent_reply = response["messages"][-1].content
        return {"output": agent_reply}
    except GuardrailException as ge:
        return {"output": f"The Action Guardrail intercepted the agent's action:\n- Outcome: {ge.decision}\n- Policy Message: {ge.message}"}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent execution error: {str(e)}"
        )