from app.engine.matcher import PolicyMatcher
from app.engine.evaluator import ConditionEvaluator


class PolicyEngine:

    def __init__(self, policy_service):

        self.policy_service = policy_service

    def evaluate(self, tool_call):

        matched = []

        for policy in self.policy_service.get_all():

            if not PolicyMatcher.matches(tool_call, policy):
                continue

            if ConditionEvaluator.evaluate(policy, tool_call):
                matched.append(policy)

        return matched