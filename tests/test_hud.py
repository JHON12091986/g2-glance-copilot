from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_telegram_brief_and_confirm() -> None:
    brief_resp = client.post(
        "/hud/telegram-brief",
        json={
            "chat_name": "Ops Alerts",
            "sender": "Luis",
            "message": "Production API latency jumped to 850ms on node 3, please check immediately",
            "voice_instruction": "Checking node 3 logs right now",
        },
    )
    assert brief_resp.status_code == 200
    brief_data = brief_resp.json()
    assert brief_data["draft_reply"] == "Checking node 3 logs right now"
    assert len(brief_data["lines"]) <= 5

    confirm_resp = client.post(
        "/hud/confirm",
        json={
            "action_id": brief_data["action_id"],
            "confirmed": True,
        },
    )
    assert confirm_resp.status_code == 200
    confirm_data = confirm_resp.json()
    assert confirm_data["status"] == "queued_for_send"
    assert confirm_data["final_reply"] == "Checking node 3 logs right now"
