from pathlib import Path

from app.models.tool_result import ToolResult


class FilesystemTool:
    def read(self, path: str) -> ToolResult:
        file_path = Path(path).expanduser()

        if not file_path.exists():
            return ToolResult(
                tool="filesystem.read",
                success=False,
                message=f"File not found: {path}",
                data={"path": path},
            )

        if file_path.is_dir():
            return ToolResult(
                tool="filesystem.read",
                success=False,
                message=f"Path is a directory, not a file: {path}",
                data={"path": path},
            )

        try:
            content = file_path.read_text(encoding="utf-8")
            return ToolResult(
                tool="filesystem.read",
                success=True,
                message=f"Read file successfully: {path}",
                data={
                    "path": path,
                    "content": content[:5000],
                    "mode": "simulation",
                },
            )
        except UnicodeDecodeError:
            return ToolResult(
                tool="filesystem.read",
                success=False,
                message=f"Unable to decode file as UTF-8: {path}",
                data={"path": path},
            )
        except Exception as e:
            return ToolResult(
                tool="filesystem.read",
                success=False,
                message=f"Error reading file: {str(e)}",
                data={"path": path},
            )