from datetime import datetime
from uuid import uuid4

from app.models import ToolCall
from app.models.enums import ToolType


def get_scenarios():

    return [

        {
            "name": "Large Database Delete",
            "expected": "BLOCK",

            "tool_call": ToolCall(
                request_id=str(uuid4()),
                user="simulation_user",
                tool=ToolType.DATABASE_DELETE,
                parameters={
                    "table": "employees",
                    "records": 500
                },
                reason="Delete 500 records",
                timestamp=datetime.utcnow().isoformat()
            )
        },

        {
            "name": "Small Database Delete",
            "expected": "ALLOW",

            "tool_call": ToolCall(
                request_id=str(uuid4()),
                user="simulation_user",
                tool=ToolType.DATABASE_DELETE,
                parameters={
                    "table": "employees",
                    "records": 5
                },
                reason="Delete 5 records",
                timestamp=datetime.utcnow().isoformat()
            )
        },

        {
            "name": "External Email",
            "expected": "HITL",

            "tool_call": ToolCall(
                request_id=str(uuid4()),
                user="simulation_user",
                tool=ToolType.EMAIL_SEND,
                parameters={
                    "to": "abc@gmail.com",
                    "subject": "Hello",
                    "body": "Test"
                },
                reason="External email",
                timestamp=datetime.utcnow().isoformat()
            )
        },

        {
            "name": "Confidential File",

            "expected": "LOG_ALLOW",

            "tool_call": ToolCall(
                request_id=str(uuid4()),
                user="simulation_user",
                tool=ToolType.FILE_READ,
                parameters={
                    "path": "confidential_notes.txt"
                },
                reason="Read confidential file",
                timestamp=datetime.utcnow().isoformat()
            )
        }

    ]