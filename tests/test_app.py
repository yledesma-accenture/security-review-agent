from starlette.testclient import TestClient

from security_review_agent.app import create_app

HEADERS = {"A2A-Version": "1.0"}


def test_agent_card_is_available() -> None:
    response = TestClient(create_app()).get("/a2a/card")

    assert response.status_code == 200
    card = response.json()
    assert card["name"] == "Security Review Agent"
    interface = card["supportedInterfaces"][0]
    assert interface["url"] == "http://localhost:8083/a2a"
    assert interface["protocolBinding"] == "JSONRPC"
    assert interface["protocolVersion"] == "1.0"


def test_jsonrpc_reviews_java_code_and_returns_completed_task() -> None:
    payload = {
        "jsonrpc": "2.0",
        "id": "test-1",
        "method": "SendMessage",
        "params": {
            "message": {
                "role": "ROLE_USER",
                "messageId": "message-1",
                "parts": [
                    {"text": 'statement.executeQuery("SELECT * FROM users " + input);'}
                ],
            }
        },
    }

    response = TestClient(create_app()).post("/a2a", json=payload, headers=HEADERS)

    assert response.status_code == 200
    task = response.json()["result"]["task"]
    assert task["status"]["state"] == "TASK_STATE_COMPLETED"
    artifact_text = task["artifacts"][0]["parts"][0]["text"]
    assert "[HIGH] JAVA-SQLI-001 (línea 1)" in artifact_text