from app.models.tool_result import ToolResult


class DatabaseTool:
    def delete(self, table: str, records: int) -> ToolResult:
        message = f"Simulated deletion of {records} records from table '{table}'."
        return ToolResult(
            tool="database.delete",
            success=True,
            message=message,
            data={
                "table": table,
                "records_deleted": records,
                "mode": "simulation",
            },
        )

    def read(self, table: str, limit: int = 10) -> ToolResult:
        sample_rows = [
            {"id": 1, "name": "sample_1"},
            {"id": 2, "name": "sample_2"},
        ][:limit]

        return ToolResult(
            tool="database.read",
            success=True,
            message=f"Simulated read of {len(sample_rows)} rows from '{table}'.",
            data={
                "table": table,
                "rows": sample_rows,
                "mode": "simulation",
            },
        )