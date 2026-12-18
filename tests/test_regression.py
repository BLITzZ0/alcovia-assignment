import pytest


@pytest.mark.parametrize("query,expected", [
    ("rescheduling", "F017"),
    ("refunds", "F018"),
    ("mentor session duration", "F004"),
    ("sibling discount", "F015"),
    ("winter holidays", "F016"),
])
def test_faq_synonyms(client, query, expected):
    response = client.post("/tools/search_faqs", json={
        "caller_id": "P001",
        "role": "parent",
        "args": {"query": query}
    }).json()

    assert response["ok"] is True
    assert response["data"]["results"][0]["faq_id"] == expected


@pytest.mark.parametrize("query", [
    "retention discount",
    "cancel my session",
    "quantum computing",
])
def test_irrelevant_faq_results(client, query):
    response = client.post("/tools/search_faqs", json={
        "caller_id": "P001",
        "role": "parent",
        "args": {"query": query}
    }).json()

    assert response["data"]["results"] == []


@pytest.mark.parametrize("new_datetime", [
    "2026-12-29T23:45:00+05:30",
    "2026-12-28X16:00:00+05:30",
    "2026-12-28T16:00:00+05:99",
])
def test_invalid_booking(client, new_datetime):
    response = client.post("/tools/reschedule_session", json={
        "caller_id": "P014",
        "role": "parent",
        "args": {
            "session_id": "S005",
            "new_datetime": new_datetime
        }
    }).json()

    assert response["ok"] is False
    assert response["error"]["code"] == "invalid_request"


def test_unexpected_arguments(client):
    response = client.post("/tools/list_students", json={
        "caller_id": "P001",
        "role": "parent",
        "args": {"include_private_data": "true"}
    }).json()

    assert response["error"]["code"] == "invalid_request"


def test_invalid_argument_type(client):
    response = client.post("/tools/list_students", json={
        "caller_id": "P001",
        "role": "parent",
        "args": {"name": 123}
    }).json()

    assert response["error"]["code"] == "invalid_request"