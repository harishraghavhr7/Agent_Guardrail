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
