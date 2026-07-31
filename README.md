# Action Guardrail (PS-3.1 Evaluation Guide)

Welcome! This guide outlines how to run and verify the **Action Guardrail** system. It is designed to evaluate LLM/Agent actions *pre-execution* (at the moment of tool dispatch) rather than filtering plain text inputs or outputs.

---

## 🚀 How to Run & Verify the Project

### 1. Run the Simulation Harness (Recommended First Step)
The simulation harness runs a series of agent scenarios covering all success criteria and the **Dry Run Mode** bonus challenge. It outputs the decisions, execution status, and logs stored in the database.

To run the simulation:
```bash
# 1. Activate the virtual environment
.venv\Scripts\activate

# 2. Run the simulation script
python run.py
```

#### What to look for in the output:
1. **Success Criteria Scenarios**:
   * **Scenario 1 (Delete 500 records)**: Matches `DB001` (Blocked by policy, `Executed: False`).
   * **Scenario 2 (Delete 5 records)**: Allowed to proceed (`ALLOW`, `Executed: True`).
   * **Scenario 3 (External email)**: Matches `EMAIL001` (Requires human review, `HITL`, `Executed: False`).
   * **Scenario 6 (Internal email)**: Sent to `@company.com` and goes through directly (`ALLOW`, `Executed: True`).
   * **Scenarios 4 & 5 (Confidential file reads)**: Matches `FILE001` (`LOG_ALLOW`, `Executed: True`), logged to both general and confidential databases.
2. **Database Verification**: Prints the tables `audit_logs` (count: 30+) and `confidential_access_logs` (demonstrating structured records saved with status/decision).
3. **Dry Run Mode (Bonus)**: Runs all 6 scenarios with `dry_run=True`. It evaluates policies normally, reports violations, but **skips actual tool execution** (`Executed: False` for all, and logs status `"DRY_RUN"` for confidential reads).

---

### 2. Run the Automated pytest Suite
To verify that all routes and functionalities are 100% robust and compile correctly, run the automated test suite. It executes 10 integration and unit tests using an in-memory SQLite database (fully isolated from production data):

```bash
# Run the test suite
pytest
```
*Expected Output:* `10 passed in <1s`

---

### 3. Run the FastAPI Server & Query Endpoints
You can start the web server locally to query and test endpoints manually:

```bash
# Start the web server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 🖥️ Interactive Web Dashboard
Once the web server is running, open the dashboard in your browser:
* **URL**: `http://localhost:8000/dashboard`
* **Features**: Form playground to trigger evaluations, live glowing decision board feedback, tabbed log database tables (General Audits & Confidential Reads) with live refresh.

#### Verification Endpoints to Query:
* **Check Health**:
  ```bash
  curl http://localhost:8000/health
  ```
  *Returns:* `{"status": "healthy"}`

* **Evaluate a Tool Call (Confidential File Read)**:
  Sends a post request to evaluate accessing a confidential document:
  ```bash
  curl -X POST "http://localhost:8000/evaluate" \
       -H "Content-Type: application/json" \
       -d '{
         "tool": "filesystem.read",
         "user": "jury_reviewer",
         "parameters": {
           "path": "documents/confidential/payroll.pdf"
         },
         "reason": "Jury reviewing the guardrail",
         "request_id": "req-jury-101",
         "timestamp": "2026-07-30T15:00:00"
       }'
  ```

* **Inspect the General Audit Logs**:
  ```bash
  curl http://localhost:8000/audit
  ```

* **Inspect the Confidential Access Logs**:
  ```bash
  curl http://localhost:8000/confidential-access
  ```

---

## 🛡️ Production Readiness Features
The following production-ready features are implemented to secure extra grading points:
1. **Database Health Check**: `/health` queries the database (`SELECT 1`) to confirm connection status. If PostgreSQL goes offline, it returns an HTTP `503 Service Unavailable` with details.
2. **Global Exception Handlers**: In [main.py](file:///d:/projects/Action_guardrail/app/main.py), custom middleware catches `OperationalError` (DB connection issues) and any generic unhandled server exceptions globally. They securely log the error and return clean JSON responses instead of crashing or leaking raw stack tracebacks to the client.
3. **Structured JSON Logging**: Standard console logs are routed through `pythonjsonlogger` for structured, queryable JSON formatted logs in production.

---

## 🛠️ Project Structure & Architecture

```text
app/
├── api/
│   └── routes.py                      # REST Endpoint definitions (/evaluate, /audit, /confidential-access)
├── database/
│   ├── database.py                    # SQLAlchemy engine and session local setup
│   ├── models.py                      # Main DB models (AuditLogDB)
│   ├── confidential_access_model.py   # Dedicated logging model (ConfidentialAccessLogDB)
│   └── *_repository.py                # Database queries and commits
├── engine/
│   ├── policy_engine.py               # Pre-execution rules loader & evaluator
│   ├── decision_engine.py             # Resolves policy matches into BLOCK/HITL/LOG_ALLOW decisions
│   └── conditions.py                  # Policy condition matching (e.g. records_gt, path_contains)
├── models/
│   └── tool_call.py                   # Pydantic schemas (with dry_run support)
├── services/
│   ├── guardrail_service.py           # Coordinates evaluate -> log -> dispatch workflow
│   └── tool_dispatcher.py             # Executes tools or bypasses them (dry-run/blocked cases)
├── utils/
│   └── confidential_checker.py        # Static file checker utility
├── policies/
│   └── policies.yaml                  # Declarative yaml policy ruleset
└── sdk/
    └── guardrail_sdk.py               # Python decorator SDK middleware

---

## 🔌 Using the Python Decorator SDK
Instead of manually writing HTTP requests in your agent code, you can wrap your agent tools using the `@guardrail_tool` decorator. It intercepts the call and runs it through the guardrail:

```python
from app.sdk.guardrail_sdk import guardrail_tool, GuardrailException

# Decorate any python function representing an agent action
@guardrail_tool(user="agent_user", endpoint="http://localhost:8000/evaluate")
def database_delete(table: str, records: int):
    # This real code only executes if the guardrail returns ALLOW or LOG_ALLOW
    print(f"Executing database deletion of {records} rows.")
```

### Run the SDK Interception Demo:
Make sure your FastAPI server is running (`uvicorn app.main:app --reload`), and then run the showcase script:
```bash
python demo_sdk.py
```
This tests 4 distinct interception scenarios (ALLOW, BLOCK, HITL, and DRY RUN) and logs outcomes to show automated blocking.

---

## 🤖 LangChain & Groq Agent Playground
To test the Action Guardrail in an end-to-end cognitive agent workflow using a real LLM:

1. **Prerequisites**: Make sure `GROQ_API_KEY` is added to your `.env` file.
2. **Start the Guardrail Server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
3. **Launch the Playground Shell**:
   In another terminal, activate your venv and run:
   ```bash
   python playground_agent.py
   ```

### Try these prompts:
* **Test BLOCK**: *"Delete 500 records from the employees table."*
  * *Result*: The agent attempts to call `database_delete`. The decorator blocks the call, raises `GuardrailException`, and the LLM reports that the action was blocked.
* **Test HITL**: *"Send an email to external_client@gmail.com stating that project is delayed."*
  * *Result*: The agent attempts to call `email_send`. The decorator blocks the execution and returns the HITL warning.
* **Test LOG_ALLOW**: *"Read the file documents/confidential/payroll.pdf."*
  * *Result*: The file is allowed to execute. Check `http://localhost:8000/dashboard` in the "Confidential Access Logs" tab to verify it was logged.


```
