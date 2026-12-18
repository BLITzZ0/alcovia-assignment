import pytest


def call_tool(client, tool, caller, role, args):
    return client.post(f"/tools/{tool}", json={
        "caller_id": caller,
        "role": role,
        "args": args
    }).json()


def test_ambiguous_name(client):
    result = call_tool(
        client, "list_students", "C02", "coach",
        {"name": "Aarav"}
    )

    ids = {s["student_id"] for s in result["data"]["students"]}

    assert ids == {"ST003", "ST011"}


def test_case_insensitive_search(client):
    result = call_tool(
        client, "list_students", "C02", "coach",
        {"name": "  AARAV KHANNA  "}
    )

    assert result["data"]["students"][0]["student_id"] == "ST011"


def test_unknown_student_name(client):
    result = call_tool(
        client, "list_students", "C02", "coach",
        {"name": "UnknownXYZ"}
    )

    assert result["data"]["students"] == []


def test_missing_roadmap(client):
    result = call_tool(
        client, "get_roadmap", "ST015", "teen",
        {"student_id": "ST015"}
    )

    assert result["ok"] is False
    assert result["error"]["code"] == "not_found"


def test_empty_progress(client):
    result = call_tool(
        client, "get_progress", "ST015", "teen",
        {"student_id": "ST015"}
    )

    assert result["data"]["entries"] == []


def test_mixed_date_formats(client):
    result = call_tool(
        client, "get_progress", "ST002", "teen",
        {"student_id": "ST002"}
    )

    dates = [e["date"] for e in result["data"]["entries"]]

    assert "2026-12-17" in dates
    assert dates == sorted(dates)


def test_inclusive_date_range(client):
    result = call_tool(
        client, "get_progress", "P012", "parent",
        {
            "student_id": "ST012",
            "from": "2026-12-05",
            "to": "2026-12-10"
        }
    )

    ids = [e["log_id"] for e in result["data"]["entries"]]

    assert ids == ["L046", "L047"]


@pytest.mark.parametrize("start,end", [
    ("2026-12-20", "2026-12-01"),
    ("invalid", "2026-12-01"),
    ("2026-02-30", "2026-12-01"),
])
def test_invalid_dates(client, start, end):
    result = call_tool(
        client, "get_progress", "ST001", "teen",
        {
            "student_id": "ST001",
            "from": start,
            "to": end
        }
    )

    assert result["error"]["code"] == "invalid_request"


@pytest.mark.parametrize("query,latest,outdated", [
    ("refund policy", "F018", "F003"),
    ("reschedule a session", "F017", "F002"),
])
def test_latest_faq(client, query, latest, outdated):
    result = call_tool(
        client, "search_faqs", "P001", "parent",
        {"query": query}
    )

    ids = [faq["faq_id"] for faq in result["data"]["results"]]

    assert ids[0] == latest
    assert outdated not in ids


def test_internal_faq_coach_access(client):
    result = call_tool(
        client, "search_faqs", "C01", "coach",
        {"query": "escalation SLA"}
    )

    assert result["data"]["results"][0]["faq_id"] == "F021"


def test_irrelevant_faq(client):
    result = call_tool(
        client, "search_faqs", "ST001", "teen",
        {"query": "quantum physics black holes"}
    )

    assert result["data"]["results"] == []


def test_empty_feedback(client):
    result = call_tool(
        client, "log_feedback", "ST001", "teen",
        {"student_id": "ST001", "text": "   "}
    )

    assert result["error"]["code"] == "invalid_request"


def test_missing_escalation_summary(client):
    result = call_tool(
        client, "escalate_to_coach", "P001", "parent",
        {
            "student_id": "ST001",
            "reason": "mentor_change"
        }
    )

    assert result["error"]["code"] == "invalid_request"


def test_invalid_session_status(client):
    result = call_tool(
        client, "list_sessions", "ST001", "teen",
        {
            "student_id": "ST001",
            "status": "random"
        }
    )

    assert result["error"]["code"] == "invalid_request"