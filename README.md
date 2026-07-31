# Action Guardrail (Pre-Execution Governance System)

Welcome to the **Action Guardrail** project. This system evaluates LLM/Agent actions *pre-execution* (at the moment of tool dispatch) rather than filtering plain text inputs or outputs.

Deployed Endpoint: [http://54.221.20.45:8000/](http://54.221.20.45:8000/)

---

## 🚀 Key Features
1. **Dynamic Hot-Reloading**: Edit security policies in [policies.yaml](file:///d:/projects/Action_guardrail/app/policies/policies.yaml) and the engine reloads them on the next evaluation request with zero downtime.
2. **Platform Agnostic REST API**: Centralized FastAPI backend evaluates tools, manages human review workflows, and records transaction logs.
3. **Decorator SDK Interceptor**: A simple `@guardrail_tool` Python decorator wraps local agent function tool implementations to intercept execution and check against the guardrail.
4. **Live dark-mode Dashboard**: Rendered directly at the root URL `/` for interactive agent playgrounds, real-time audit queries, and manual API tester forms.
5. **Robust Testing & Simulation**: Automated integration test suites (14 tests) passing cleanly using memory-isolated DBs.

---

## 🛠️ System Architecture

```mermaid
graph TD
    User[Web Interface / Client] -->|Submit Request| API[FastAPI Web Server]
    API -->|Evaluate Parameters| Engine[Policy Matching Engine]
    Engine -->|Read Rules| YAML[policies.yaml]
    Engine -->|Calculate Decisions| Decision[Decision Resolution]
    Decision -->|ALLOW / LOG_ALLOW| Execute[Execute & Logs]
    Decision -->|BLOCK / HITL| Block[Block & Alerts]
    Execute -->|Write Audit| DB[(Audit Log Table)]
    Block -->|Write HITL request| HITLDB[(HITL Request Table)]
```

### Main Directories
* **`app/api/`**: REST API routes definition (evaluation, audit queries).
* **`app/engine/`**: Policy parser matching logic and priority decision resolution engine.
* **`app/database/`**: SQLAlchemy models, configurations, and repository classes.
* **`app/sdk/`**: Client integration decorator wrapper helper code.
* **`static/`**: HTML/CSS/JS frontend files (loaded on root `/`).
* **`tests/`**: Pytest automated test scripts.

---

## 🚀 How to Run locally

### 1. Run the Python Simulation Harness
To verify the policy logic against all 6 default evaluation scenarios:
```bash
# 1. Activate venv
.venv\Scripts\activate

# 2. Run simulation script
python run.py
```

### 2. Execute Automated Tests
To run the 14-test pytest suite:
```bash
pytest
```

### 3. Start the FastAPI Server
To launch the backend server locally:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Then navigate to `http://localhost:8000/` to open the Interactive Dashboard.

---

## 🌐 How to Deploy to AWS EC2

This repository includes a script that installs all dependencies (Docker, Docker Compose) and starts the stack automatically on an Ubuntu/Debian instance.

1. Launch an **Ubuntu Server** EC2 instance.
2. Configure Security Group to allow inbound traffic on port **`8000`**.
3. SSH into the instance, clone the project, and run:
   ```bash
   chmod +x deploy_ec2.sh
   ./deploy_ec2.sh
   ```
4. Update your Groq API Key by editing the created `.env` file, and restart services:
   ```bash
   nano .env
   # Add: GROQ_API_KEY=gsk_...
   docker-compose restart
   ```
5. Open your browser to `http://<YOUR_EC2_PUBLIC_IP>:8000/`.
