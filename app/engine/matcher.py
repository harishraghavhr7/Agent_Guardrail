from app.models import ToolCall, Policy


class PolicyMatcher:

    @staticmethod
    def matches(tool_call: ToolCall, policy: Policy) -> bool:
        return tool_call.tool.value == policy.action