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
        {
            "name": "Read confidential payroll -> LOG_ALLOW",
            "tool": ToolType.FILE_READ,
            "parameters": {"path": "documents/confidential/payroll.pdf"},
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

        # Verification of log databases
        from app.database.models import AuditLogDB
        from app.database.confidential_access_model import ConfidentialAccessLogDB

        audit_count = db.query(AuditLogDB).count()
        confidential_count = db.query(ConfidentialAccessLogDB).count()
        print("\n" + "=" * 60)
        print("VERIFICATION OF LOG TABLES")
        print(f"Total audit_logs count: {audit_count}")
        print(f"Total confidential_access_logs count: {confidential_count}")
        print("\nConfidential Access Logs in DB:")
        conf_logs = db.query(ConfidentialAccessLogDB).all()
        for log in conf_logs:
            print(f" - ID: {log.id}, Request ID: {log.request_id}, User: {log.user}, Path: {log.file_path}, Status: {log.status}, Decision: {log.decision}")
        print("=" * 60)


if __name__ == "__main__":
    run_simulation()