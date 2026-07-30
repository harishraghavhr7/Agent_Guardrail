import time

from sqlalchemy.orm import Session

from app.engine.decision_engine import DecisionEngine
from app.engine.policy_engine import PolicyEngine
from app.models import ToolCall
from app.models.enums import Decision
from app.services.audit_service import AuditService
from app.services.hitl_service import HITLService
from app.services.policy_service import PolicyService
from app.services.tool_dispatcher import ToolDispatcher


class GuardrailService:

    def __init__(self):
        self.policy_service = PolicyService()
        self.policy_engine = PolicyEngine(self.policy_service)
        self.decision_engine = DecisionEngine()

        self.audit_service = AuditService()
        self.dispatcher = ToolDispatcher()
        self.hitl_service = HITLService()

    def evaluate(self, db: Session, tool_call: ToolCall):

        start = time.perf_counter()

        matched_policies = self.policy_engine.evaluate(tool_call)

        decision_result = self.decision_engine.decide(
            matched_policies
        )

        elapsed = round((time.perf_counter() - start) * 1000, 2)

        self.audit_service.log(
            db=db,
            request_id=tool_call.request_id,
            user=tool_call.user,
            tool=tool_call.tool.value,
            decision=decision_result.decision.value,
            matched_rule=",".join(decision_result.matched_rules),
            reason=decision_result.reason,
            execution_time_ms=elapsed,
        )

        # -------------------------------
        # NEW HITL LOGIC
        # -------------------------------

        # Convert decision enum to string for robust comparison matching
        decision_str = getattr(decision_result.decision, "value", decision_result.decision)
        if decision_str == "HITL":

            self.hitl_service.create_request(
                db=db,
                tool_call=tool_call,
            )

        dispatch_response = self.dispatcher.dispatch(
            db=db,
            tool_call=tool_call,
            decision=decision_result.decision.value,
            matched_rules=decision_result.matched_rules,
        )
        return dispatch_response