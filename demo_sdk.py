import sys
from app.sdk.guardrail_sdk import guardrail_tool, GuardrailException

# ----------------------------------------------------
# 1. Define Agent Tools (Decorated functions)
# ----------------------------------------------------

@guardrail_tool(user="agent_decorator_demo")
def database_delete(table: str, records: int):
    print(f" -> [REAL OPERATION] database_delete executed: Cleared {records} from '{table}'.")
    return {"status": "success", "deleted": records}


@guardrail_tool(user="agent_decorator_demo")
def email_send(to: str, subject: str, body: str):
    print(f" -> [REAL OPERATION] email_send executed: Sent email to '{to}'.")
    return {"status": "sent"}


@guardrail_tool(tool="database.delete", user="agent_decorator_demo", dry_run=True)
def database_delete_dry_run(table: str, records: int):
    print(f" -> [REAL OPERATION] database_delete_dry_run executed: Cleared {records} from '{table}'.")
    return {"status": "success", "deleted": records}


# ----------------------------------------------------
# 2. Run Interception Scenarios
# ----------------------------------------------------
def run_demo():
    print("=" * 60)
    print("RUNNING INTERCEPTOR SDK MIDDLEWARE DEMONSTRATION")
    print("=" * 60)

    # Test Case 1: ALLOW
    print("\n[Test Case 1] Small database delete (ALLOW)")
    try:
        res = database_delete(table="users", records=5)
        print(f"Outcome: Success! Return value: {res}")
    except Exception as e:
        print(f"Outcome: Intercepted or Failed: {e}")

    # Test Case 2: BLOCK
    print("\n[Test Case 2] Bulk database delete (BLOCK)")
    try:
        res = database_delete(table="users", records=500)
        print(f"Outcome: Success! (This should not print): {res}")
    except GuardrailException as e:
        print(f"Outcome: INTERCEPTED SUCCESSFULLY!")
        print(f" -> Decision   : {e.decision}")
        print(f" -> Message    : {e.message}")
        print(f" -> Matched Rule: {e.matched_rules}")

    # Test Case 3: HITL
    print("\n[Test Case 3] External email send (HITL)")
    try:
        res = email_send(to="external_client@gmail.com", subject="Invoice", body="Hi")
        print(f"Outcome: Success! (This should not print): {res}")
    except GuardrailException as e:
        print(f"Outcome: INTERCEPTED SUCCESSFULLY!")
        print(f" -> Decision   : {e.decision}")
        print(f" -> Message    : {e.message}")
        print(f" -> Matched Rule: {e.matched_rules}")

    # Test Case 4: DRY RUN Mode (BLOCK rule check but dry run toggled)
    print("\n[Test Case 4] Bulk database delete with Dry Run (BLOCK rule check)")
    try:
        res = database_delete_dry_run(table="users", records=500)
        print(f"Outcome: Success! Return value: {res}")
    except GuardrailException as e:
        print(f"Outcome: Intercepted (This should not raise exception under dry run): {e}")
    except Exception as e:
        print(f"Outcome: General Exception: {e}")

    print("\n" + "=" * 60)
    print("DEMO END")
    print("=" * 60)


if __name__ == "__main__":
    # Check if uvicorn server is running by verifying connection first
    import httpx
    try:
        httpx.get("http://localhost:8000/health")
    except httpx.RequestError:
        print("Error: The Action Guardrail server is not running at http://localhost:8000.")
        print("Please start the backend server first: 'uvicorn app.main:app --reload'")
        sys.exit(1)

    run_demo()
