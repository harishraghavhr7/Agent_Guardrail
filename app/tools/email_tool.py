from app.models.tool_result import ToolResult


class EmailTool:
    def send(self, to: str, subject: str, body: str = "") -> ToolResult:
        return ToolResult(
            tool="email.send",
            success=True,
            message=f"Simulated email sent to '{to}'.",
            data={
                "to": to,
                "subject": subject,
                "body": body,
                "mode": "simulation",
            },
        )