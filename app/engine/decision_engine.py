from app.models import Policy
from app.models.decision_response import DecisionResponse
from app.models.enums import Decision


class DecisionEngine:
    """
    Determines the final decision from all matched policies.

    Priority:
        BLOCK
        HITL
        LOG_ALLOW
        ALLOW
    """

    PRIORITY = {
        Decision.ALLOW: 0,
        Decision.LOG_ALLOW: 1,
        Decision.HITL: 2,
        Decision.BLOCK: 3,
    }

    def decide(self, matched_policies: list[Policy]) -> DecisionResponse:
        """
        Returns the highest priority decision.
        """

        # No policy matched
        if not matched_policies:
            return DecisionResponse(
                decision=Decision.ALLOW,
                matched_rules=[],
                reason="No matching policy."
            )

        # Highest priority policy
        winning_policy = max(
            matched_policies,
            key=lambda policy: self.PRIORITY[policy.outcome]
        )

        return DecisionResponse(
            decision=winning_policy.outcome,
            matched_rules=[policy.id for policy in matched_policies],
            reason=winning_policy.description
        )