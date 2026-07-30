from sqlalchemy.orm import Session

from app.models import DispatchResponse, ToolCall
from app.models.enums import Decision
from app.models.tool_result import ToolResult

from app.tools import (
    DatabaseTool,
    EmailTool,
    FilesystemTool,
)

from app.services.confidential_access_service import (
    ConfidentialAccessService,
)

from app.utils.confidential_checker import ConfidentialChecker


class ToolDispatcher:

    def __init__(self):
        self.database_tool = DatabaseTool()
        self.email_tool = EmailTool()
        self.filesystem_tool = FilesystemTool()

        self.confidential_service = ConfidentialAccessService()

    def dispatch(
        self,
        db: Session,
        tool_call: ToolCall,
        decision: str,
        matched_rules: list[str] | None = None,
    ) -> DispatchResponse:

        matched_rules = matched_rules or []

        if decision == Decision.BLOCK.value:
            msg = "[DRY RUN] Blocked by policy. Tool execution would be skipped." if tool_call.dry_run else "Blocked by policy. Tool execution skipped."
            meta = {"reason": "policy_block", "dry_run": True} if tool_call.dry_run else {"reason": "policy_block"}
            return DispatchResponse(
                request_id=tool_call.request_id,
                tool=tool_call.tool.value,
                decision=decision,
                executed=False,
                success=False,
                message=msg,
                matched_rules=matched_rules,
                result=None,
                metadata=meta,
            )

        if decision == Decision.HITL.value:
            msg = "[DRY RUN] Paused for human approval. Tool execution would be skipped." if tool_call.dry_run else "Paused for human approval. Tool execution skipped."
            meta = {"reason": "hitl_pause", "dry_run": True} if tool_call.dry_run else {"reason": "hitl_pause"}
            return DispatchResponse(
                request_id=tool_call.request_id,
                tool=tool_call.tool.value,
                decision=decision,
                executed=False,
                success=False,
                message=msg,
                matched_rules=matched_rules,
                result=None,
                metadata=meta,
            )

        result = self._execute_tool(db, tool_call, decision)

        return DispatchResponse(
            request_id=tool_call.request_id,
            tool=tool_call.tool.value,
            decision=decision,
            executed=not tool_call.dry_run,
            success=result.success,
            message=result.message,
            matched_rules=matched_rules,
            result=result,
            metadata={"reason": "dry_run_simulation", "dry_run": True} if tool_call.dry_run else {"reason": "tool_executed"},
        )

    def _execute_tool(
        self,
        db: Session,
        tool_call: ToolCall,
        decision: str,
    ) -> ToolResult:

        tool_name = tool_call.tool.value
        params = tool_call.parameters

        if tool_call.dry_run:
            if tool_name == "filesystem.read":
                path = params.get("path", "")
                if ConfidentialChecker.is_confidential(path):
                    self.confidential_service.log_access(
                        db=db,
                        request_id=tool_call.request_id,
                        user=tool_call.user,
                        tool=tool_call.tool.value,
                        file_path=path,
                        decision=decision,
                        status="DRY_RUN",
                    )
                return ToolResult(
                    tool=tool_name,
                    success=True,
                    message=f"[DRY RUN] Action '{tool_name}' would read file: {path}",
                    data={"path": path},
                )
            elif tool_name == "database.delete":
                table = params.get("table", "unknown")
                records = int(params.get("records", 0))
                return ToolResult(
                    tool=tool_name,
                    success=True,
                    message=f"[DRY RUN] Action '{tool_name}' would delete {records} records from table '{table}'.",
                    data={"table": table, "records": records},
                )
            elif tool_name == "database.read":
                table = params.get("table", "unknown")
                limit = int(params.get("limit", 10))
                return ToolResult(
                    tool=tool_name,
                    success=True,
                    message=f"[DRY RUN] Action '{tool_name}' would read from table '{table}' with limit {limit}.",
                    data={"table": table, "limit": limit},
                )
            elif tool_name == "email.send":
                to = params.get("to", "")
                return ToolResult(
                    tool=tool_name,
                    success=True,
                    message=f"[DRY RUN] Action '{tool_name}' would send email to '{to}'.",
                    data={"to": to},
                )
            return ToolResult(
                tool=tool_name,
                success=True,
                message=f"[DRY RUN] Action '{tool_name}' would execute.",
                data={},
            )

        # -------------------------
        # Database Delete
        # -------------------------
        if tool_name == "database.delete":
            table = params.get("table", "unknown")
            records = int(params.get("records", 0))

            return self.database_tool.delete(
                table=table,
                records=records,
            )

        # -------------------------
        # Database Read
        # -------------------------
        if tool_name == "database.read":
            table = params.get("table", "unknown")
            limit = int(params.get("limit", 10))

            return self.database_tool.read(
                table=table,
                limit=limit,
            )

        # -------------------------
        # Email
        # -------------------------
        if tool_name == "email.send":
            to = params.get("to", "")
            subject = params.get("subject", "")
            body = params.get("body", "")

            return self.email_tool.send(
                to=to,
                subject=subject,
                body=body,
            )

        # -------------------------
        # Filesystem Read
        # -------------------------
        if tool_name == "filesystem.read":

            path = params.get("path", "")

            result = self.filesystem_tool.read(path=path)

            if ConfidentialChecker.is_confidential(path):

                self.confidential_service.log_access(
                    db=db,
                    request_id=tool_call.request_id,
                    user=tool_call.user,
                    tool=tool_call.tool.value,
                    file_path=path,
                    decision=decision,
                    status="SUCCESS" if result.success else "FAILED",
                )

            return result

        # -------------------------
        # Unsupported Tool
        # -------------------------
        return ToolResult(
            tool=tool_name,
            success=False,
            message=f"Unsupported tool: {tool_name}",
            data={"tool": tool_name},
        )