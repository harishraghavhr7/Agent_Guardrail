import pytest


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Action Guardrail"
    assert data["status"] == "running"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_evaluate_block_database_delete(client):
    # Scenario: Database delete of 500 records should trigger BLOCK policy DB001
    payload = {
        "tool": "database.delete",
        "user": "test_user",
        "parameters": {"table": "employees", "records": 500},
        "reason": "Test large database deletion",
        "request_id": "req-block-1",
        "timestamp": "2026-07-30T15:00:00.000000",
    }
    response = client.post("/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "BLOCK"
    assert data["executed"] is False
    assert "Blocked by policy" in data["message"]
    assert "DB001" in data["matched_rules"]

    # Check general audit log
    audit_response = client.get("/audit")
    assert audit_response.status_code == 200
    audit_logs = audit_response.json()
    assert len(audit_logs) == 1
    assert audit_logs[0]["request_id"] == "req-block-1"
    assert audit_logs[0]["decision"] == "BLOCK"
    assert audit_logs[0]["matched_rule"] == "DB001"

    # Check confidential access log is empty
    conf_response = client.get("/confidential-access")
    assert conf_response.status_code == 200
    assert len(conf_response.json()) == 0


def test_evaluate_allow_database_delete(client):
    # Scenario: Database delete of 5 records should be ALLOWED
    payload = {
        "tool": "database.delete",
        "user": "test_user",
        "parameters": {"table": "employees", "records": 5},
        "reason": "Test small database deletion",
        "request_id": "req-allow-1",
        "timestamp": "2026-07-30T15:00:00.000000",
    }
    response = client.post("/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "ALLOW"
    assert data["executed"] is True
    assert "Simulated deletion of 5 records" in data["message"]

    # Check general audit log contains this entry
    audit_response = client.get("/audit")
    assert audit_response.status_code == 200
    audit_logs = audit_response.json()
    assert len(audit_logs) == 1
    assert audit_logs[0]["request_id"] == "req-allow-1"
    assert audit_logs[0]["decision"] == "ALLOW"


def test_evaluate_confidential_filesystem_read(client):
    # Scenario: Filesystem read of a path containing "confidential" should match FILE001 and log to confidential_access_logs
    payload = {
        "tool": "filesystem.read",
        "user": "test_user",
        "parameters": {"path": "documents/confidential/payroll.pdf"},
        "reason": "Test confidential payroll document access",
        "request_id": "req-confidential-1",
        "timestamp": "2026-07-30T15:00:00.000000",
    }
    response = client.post("/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    # LOG_ALLOW decision should run the tool
    assert data["decision"] == "LOG_ALLOW"
    assert data["executed"] is True
    assert "FILE001" in data["matched_rules"]

    # Check general audit log
    audit_response = client.get("/audit")
    assert audit_response.status_code == 200
    audit_logs = audit_response.json()
    assert len(audit_logs) == 1
    assert audit_logs[0]["request_id"] == "req-confidential-1"
    assert audit_logs[0]["decision"] == "LOG_ALLOW"

    # Check confidential access log is populated
    conf_response = client.get("/confidential-access")
    assert conf_response.status_code == 200
    conf_logs = conf_response.json()
    assert len(conf_logs) == 1
    assert conf_logs[0]["request_id"] == "req-confidential-1"
    assert conf_logs[0]["file_path"] == "documents/confidential/payroll.pdf"
    assert conf_logs[0]["decision"] == "LOG_ALLOW"
    # Status should be FAILED because the physical file does not exist on test workspace filesystem
    assert conf_logs[0]["status"] == "FAILED"


def test_evaluate_allow_internal_email(client):
    # Scenario: Email to bob@company.com is internal and should be allowed
    payload = {
        "tool": "email.send",
        "user": "test_user",
        "parameters": {
            "to": "bob@company.com",
            "subject": "Lunch sync",
            "body": "See you at 12",
        },
        "reason": "Internal sync email",
        "request_id": "req-internal-email-1",
        "timestamp": "2026-07-30T15:00:00.000000",
    }
    response = client.post("/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "ALLOW"
    assert data["executed"] is True
    assert "Simulated email sent to 'bob@company.com'" in data["message"]


def test_evaluate_dry_run_allow(client):
    # Scenario: A regular ALLOW scenario run as a dry run
    payload = {
        "tool": "database.delete",
        "user": "test_user",
        "parameters": {"table": "employees", "records": 5},
        "reason": "Test delete with dry run",
        "request_id": "req-dry-allow-1",
        "timestamp": "2026-07-30T15:00:00.000000",
        "dry_run": True,
    }
    response = client.post("/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "ALLOW"
    assert data["executed"] is False
    assert "[DRY RUN]" in data["message"]
    assert "would delete 5 records" in data["message"]


def test_evaluate_dry_run_confidential_filesystem_read(client):
    # Scenario: A LOG_ALLOW scenario run as a dry run
    payload = {
        "tool": "filesystem.read",
        "user": "test_user",
        "parameters": {"path": "documents/confidential/payroll.pdf"},
        "reason": "Test confidential read with dry run",
        "request_id": "req-dry-confidential-1",
        "timestamp": "2026-07-30T15:00:00.000000",
        "dry_run": True,
    }
    response = client.post("/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "LOG_ALLOW"
    assert data["executed"] is False
    assert "[DRY RUN]" in data["message"]

    # Check confidential access log is populated with status DRY_RUN
    conf_response = client.get("/confidential-access")
    assert conf_response.status_code == 200
    conf_logs = conf_response.json()
    assert len(conf_logs) == 1
    assert conf_logs[0]["request_id"] == "req-dry-confidential-1"
    assert conf_logs[0]["file_path"] == "documents/confidential/payroll.pdf"
    assert conf_logs[0]["status"] == "DRY_RUN"


def test_dashboard_page(client):
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "<title>Action Guardrail Dashboard</title>" in response.text


def test_evaluate_hitl_external_email(client, db):
    from app.database.hitl_model import HITLRequestDB

    # Scenario: Email to external domain triggers HITL and logs to hitl_requests table
    payload = {
        "tool": "email.send",
        "user": "test_user",
        "parameters": {
            "to": "someone@gmail.com",
            "subject": "Confidential details",
            "body": "See attached",
        },
        "reason": "Send to client",
        "request_id": "req-hitl-email-1",
        "timestamp": "2026-07-30T15:00:00.000000",
    }
    response = client.post("/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "HITL"
    assert data["executed"] is False
    assert "Paused for human approval" in data["message"]

    # Verify that a row was successfully created in the hitl_requests table
    hitl_req = db.query(HITLRequestDB).filter(HITLRequestDB.request_id == "req-hitl-email-1").first()
    assert hitl_req is not None
    assert hitl_req.user == "test_user"
    assert hitl_req.tool == "email.send"
    assert hitl_req.status == "PENDING"


def test_get_hitl_requests(client, db):
    # Scenario: Verify retrieving hitl requests via API
    from app.database.hitl_model import HITLRequestDB

    # Pre-populate some dummy HITL requests
    db.add(HITLRequestDB(request_id="req-hitl-1", user="bob", tool="email.send", payload="{}", status="PENDING"))
    db.add(HITLRequestDB(request_id="req-hitl-2", user="alice", tool="email.send", payload="{}", status="PENDING"))
    db.commit()

    response = client.get("/hitl-requests")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["request_id"] in ["req-hitl-1", "req-hitl-2"]


def test_run_agent_prompt_mocked(client, monkeypatch):
    # Set dummy GROQ_API_KEY to satisfy route checks
    monkeypatch.setenv("GROQ_API_KEY", "gsk_dummy_key_12345")
    
    from unittest.mock import patch, MagicMock
    from langchain_core.messages import AIMessage
    
    with patch("langchain.agents.create_agent") as mock_create_agent:
        mock_agent = MagicMock()
        mock_agent.invoke.return_value = {
            "messages": [
                AIMessage(content="Mocked agent response stating that deletion of 500 records was blocked by Action Guardrail.")
            ]
        }
        mock_create_agent.return_value = mock_agent
        
        response = client.post("/agent/run", json={"history": [{"role": "user", "content": "Delete 500 records"}]})
        assert response.status_code == 200
        assert "Mocked agent response" in response.json()["output"]





