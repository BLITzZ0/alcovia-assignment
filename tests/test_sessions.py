import pytest
import json
from app.core import database


def reschedule(client, caller, session, time):
    return client.post("/tools/reschedule_session", json={
        "caller_id": caller,
        "role": "parent",
        "args": {
            "session_id": session,
            "new_datetime": time
        }
    }).json()


@pytest.mark.parametrize("caller,session,time", [
    # Past datetime
    ("P014", "S005", "2026-12-10T17:30:00+05:30"),

    # Invalid datetime
    ("P014", "S005", "invalid-date"),

    # Missing timezone
    ("P014", "S005", "2026-12-28T17:30:00"),

    # Cancelled session
    ("P005", "S009", "2026-12-28T17:30:00+05:30"),

    # Completed session
    ("P010", "S008", "2026-12-28T17:30:00+05:30"),

    # Less than 12 hours notice
    ("P008", "S007", "2026-12-28T17:30:00+05:30"),

    # Winter break
    ("P014", "S005", "2026-12-31T17:30:00+05:30"),

    # Winter break in January
    ("P014", "S005", "2027-01-02T17:30:00+05:30"),

    # Unchanged datetime
    ("P014", "S005", "2026-12-29T16:30:00+05:30"),

    # Student scheduling conflict
    ("P004", "S003", "2026-12-24T17:15:00+05:30"),

    # Mentor scheduling conflict
    ("P001", "S001", "2026-12-26T16:15:00+05:30"),

    # Past session incorrectly marked scheduled
    ("P002", "S006", "2026-12-28T17:30:00+05:30"),
])
def test_invalid_rescheduling(client, caller, session, time):
    result = reschedule(client, caller, session, time)

    assert result["ok"] is False
    assert result["error"]["code"] == "invalid_request"
    assert database.ACTION_LOG.read_text() == ""


def test_nonexistent_session(client):
    result = reschedule(
        client, "P014", "S999", "2026-12-28T17:30:00+05:30"
    )

    assert result["ok"] is False
    assert result["error"]["code"] == "not_found"


def test_reschedule_persistence(client):
    new_time = "2026-12-28T17:30:00+05:30"

    result = reschedule(client, "P014", "S005", new_time)

    assert result["ok"] is True

    response = client.post("/tools/list_sessions", json={
        "caller_id": "P014",
        "role": "parent",
        "args": {
            "student_id": "ST014",
            "status": "upcoming"
        }
    }).json()

    session = next(
        s for s in response["data"]["sessions"]
        if s["session_id"] == "S005"
    )

    assert session["start"] == new_time


def test_action_logged(client):
    result = reschedule(
        client, "P014", "S005", "2026-12-28T17:30:00+05:30"
    )

    assert result["ok"] is True

    log = json.loads(database.ACTION_LOG.read_text())

    assert log["action"] == "reschedule_session"
    assert log["details"]["session_id"] == "S005"


def test_reset_restores_session(client):
    result = reschedule(
        client, "P014", "S005", "2026-12-28T17:30:00+05:30"
    )

    assert result["ok"] is True

    client.post("/reset")

    session = next(
        s for s in database.db["sessions"]
        if s["session_id"] == "S005"
    )

    assert session["start"] == "2026-12-29T16:30:00+05:30"
    assert database.ACTION_LOG.read_text() == ""


def test_monthly_limit(client):
    for day in [22, 23, 24]:
        result = reschedule(
            client,
            "P014",
            "S005",
            f"2026-12-{day}T14:00:00+05:30"
        )

        assert result["ok"] is True

    result = reschedule(
        client, "P014", "S005", "2026-12-25T14:00:00+05:30"
    )

    assert result["ok"] is False
    assert "limit" in result["error"]["message"].lower()


def test_duplicate_sessions_removed(client):
    sessions = database.db["sessions"]
    ids = [s["session_id"] for s in sessions]

    assert len(ids) == len(set(ids))
    assert ids.count("S057") == 1