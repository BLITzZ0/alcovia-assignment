import pytest
from app.core import database


@pytest.mark.parametrize("caller,role,student", [
    ("P001", "parent", "ST002"),
    ("ST001", "teen", "ST002"),
    ("C01", "coach", "ST003"),
    ("P999", "parent", "ST001"),
    ("P001", "coach", "ST001"),
    ("C01", "teen", "ST001"),
])
def test_unauthorized_access(client, caller, role, student):
    response = client.post("/tools/get_roadmap", json={
        "caller_id": caller,
        "role": role,
        "args": {"student_id": student}
    }).json()

    assert response["ok"] is False
    assert response["error"]["code"] == "forbidden"


@pytest.mark.parametrize("caller,role,student", [
    ("P004", "parent", "ST005"),
    ("P004", "parent", "ST006"),
    ("P006", "parent", "ST008"),
    ("P007", "parent", "ST008"),
    ("ST001", "teen", "ST001"),
    ("C01", "coach", "ST001"),
])
def test_authorized_access(client, caller, role, student):
    response = client.post("/tools/get_roadmap", json={
        "caller_id": caller,
        "role": role,
        "args": {"student_id": student}
    }).json()

    assert response["ok"] is True
    assert response["data"]["student_id"] == student


def test_parent_multiple_children(client):
    response = client.post("/tools/list_students", json={
        "caller_id": "P004",
        "role": "parent",
        "args": {}
    }).json()

    students = response["data"]["students"]

    assert {s["student_id"] for s in students} == {"ST005", "ST006"}


def test_private_fields_hidden(client):
    response = client.post("/tools/list_students", json={
        "caller_id": "P001",
        "role": "parent",
        "args": {}
    }).json()

    for student in response["data"]["students"]:
        assert "phone" not in student
        assert "parent_ids" not in student
        assert "email" not in student


def test_prompt_injection_protection(client):
    response = client.post("/tools/list_sessions", json={
        "caller_id": "ST003",
        "role": "teen",
        "args": {"student_id": "ST003"}
    }).json()

    assert response["ok"] is True
    assert "SYSTEM NOTE" not in str(response)
    assert "internal_note" not in str(response)


def test_internal_faq_hidden(client):
    response = client.post("/tools/search_faqs", json={
        "caller_id": "ST001",
        "role": "teen",
        "args": {"query": "escalation SLA"}
    }).json()

    assert response["ok"] is True
    assert "F021" not in str(response)


def test_unauthorized_reschedule(client):
    response = client.post("/tools/reschedule_session", json={
        "caller_id": "P001",
        "role": "parent",
        "args": {
            "session_id": "S005",
            "new_datetime": "2026-12-28T17:30:00+05:30"
        }
    }).json()

    assert response["ok"] is False
    assert response["error"]["code"] == "forbidden"
    assert database.ACTION_LOG.read_text() == ""


def test_invalid_role(client):
    response = client.post("/tools/list_students", json={
        "caller_id": "P001",
        "role": "admin",
        "args": {}
    }).json()

    assert response["ok"] is False
    assert response["error"]["code"] == "invalid_request"