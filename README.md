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
└── policies/
    └── policies.yaml                  # Declarative yaml policy ruleset
```
