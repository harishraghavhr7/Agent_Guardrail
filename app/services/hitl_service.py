import json

from sqlalchemy.orm import Session

from app.database.hitl_repository import HITLRepository
from app.services.tool_dispatcher import ToolDispatcher
from app.models import ToolCall


class HITLService:

    def __init__(self):
        self.repository = HITLRepository()
        self.dispatcher = ToolDispatcher()

    def create_request(
        self,
        db: Session,
        tool_call: ToolCall,
    ):
        """
        Save a tool call that requires human approval.
        """
        print("comes here")
        return self.repository.create(
            db=db,
            request_id=tool_call.request_id,
            user=tool_call.user,
            tool=tool_call.tool.value,
            payload=json.dumps(tool_call.model_dump(), default=str),
        )

    def get_pending_requests(self, db: Session):
        """
        Return every HITL request.
        """
        return self.repository.get_all(db)

    def approve_request(
        self,
        db: Session,
        request_id: str,
    ):
        """
        Approve a pending request and execute the tool.
        """

        request = self.repository.get(db, request_id)

        if request is None:
            raise ValueError("Request not found.")

        if request.status == "APPROVED":
            raise ValueError("Request already approved.")

        self.repository.approve(db, request)

        payload = json.loads(request.payload)

        tool_call = ToolCall.model_validate(payload)

        result = self.dispatcher.dispatch(
            tool_call=tool_call,
            decision="ALLOW",
            matched_rules=[],
        )

        return result