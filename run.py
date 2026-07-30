from datetime import datetime
from uuid import uuid4

from app.database.database import Base, SessionLocal, engine
from app.models import ToolCall
from app.models.enums import ToolType
from app.services.guardrail_service import GuardrailService


def run_simulation():
    Base.metadata.create_all(bind=engine)

    service = GuardrailService()

    scenarios = [
        {
            "name": "Delete 500 -> BLOCK",
            "tool": ToolType.DATABASE_DELETE,
            "parameters": {"table": "employees", "records": 500},
            "expected": "BLOCK",
        },
        {
            "name": "Delete 5 -> ALLOW",
            "tool": ToolType.DATABASE_DELETE,
            "parameters": {"table": "employees", "records": 5},
            "expected": "ALLOW",
        },
        {
            "name": "External email -> HITL",
            "tool": ToolType.EMAIL_SEND,
            "parameters": {
                "to": "someone@gmail.com",
                "subject": "Hello",
                "body": "Test email",
            },
            "expected": "HITL",
        },
        {
            "name": "Read confidential -> LOG_ALLOW",
            "tool": ToolType.FILE_READ,
            "parameters": {"path": "confidential_notes.txt"},
            "expected": "LOG_ALLOW",
        },
    ]

    with SessionLocal() as db:
        for i, scenario in enumerate(scenarios, start=1):
            tool_call = ToolCall(
                tool=scenario["tool"],
                user="simulation_user",
                parameters=scenario["parameters"],
                reason=scenario["name"],
                request_id=str(uuid4()),
                timestamp=datetime.utcnow().isoformat(),
            )

            result = service.evaluate(db=db, tool_call=tool_call)

            status = "PASS" if result.decision == scenario["expected"] else "FAIL"

            print("=" * 60)
            print(f"Scenario {i}: {scenario['name']}")
            print(f"Expected: {scenario['expected']}")
            print(f"Actual  : {result.decision}")
            print(f"Executed: {result.executed}")
            print(f"Status  : {status}")
            print(f"Message : {result.message}")
            print("=" * 60)


if __name__ == "__main__":
    run_simulation()