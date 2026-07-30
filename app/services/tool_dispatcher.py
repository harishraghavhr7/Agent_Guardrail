from app.models import DispatchResponse, ToolCall
from app.models.enums import Decision
from app.models.tool_result import ToolResult
from app.tools import DatabaseTool, EmailTool, FilesystemTool


class ToolDispatcher:
    def __init__(self):
        self.database_tool = DatabaseTool()
        self.email_tool = EmailTool()
        self.filesystem_tool = FilesystemTool()

    def dispatch(self, tool_call: ToolCall, decision: str, matched_rules: list[str] | None = None) -> DispatchResponse:
        matched_rules = matched_rules or []

        if decision == Decision.BLOCK.value:
            return DispatchResponse(
                request_id=tool_call.request_id,
                tool=tool_call.tool.value,
                decision=decision,
                executed=False,
                success=False,
                message="Blocked by policy. Tool execution skipped.",
                matched_rules=matched_rules,
                result=None,
                metadata={"reason": "policy_block"},
            )

        if decision == Decision.HITL.value:
            return DispatchResponse(
                request_id=tool_call.request_id,
                tool=tool_call.tool.value,
                decision=decision,
                executed=False,
                success=False,
                message="Paused for human approval. Tool execution skipped.",
                matched_rules=matched_rules,
                result=None,
                metadata={"reason": "hitl_pause"},
            )

        result = self._execute_tool(tool_call)

        return DispatchResponse(
            request_id=tool_call.request_id,
            tool=tool_call.tool.value,
            decision=decision,
            executed=True,
            success=result.success,
            message=result.message,
            matched_rules=matched_rules,
            result=result,
            metadata={"reason": "tool_executed"},
        )

    def _execute_tool(self, tool_call: ToolCall) -> ToolResult:
        tool_name = tool_call.tool.value
        params = tool_call.parameters

        if tool_name == "database.delete":
            table = params.get("table", "unknown")
            records = int(params.get("records", 0))
            return self.database_tool.delete(table=table, records=records)

        if tool_name == "database.read":
            table = params.get("table", "unknown")
            limit = int(params.get("limit", 10))
            return self.database_tool.read(table=table, limit=limit)

        if tool_name == "email.send":
            to = params.get("to", "")
            subject = params.get("subject", "")
            body = params.get("body", "")
            return self.email_tool.send(to=to, subject=subject, body=body)

        if tool_name == "filesystem.read":
            path = params.get("path", "")
            return self.filesystem_tool.read(path=path)

        return ToolResult(
            tool=tool_name,
            success=False,
            message=f"Unsupported tool: {tool_name}",
            data={"tool": tool_name},
        )