import pytest
from copy import deepcopy
from app.core.database import load_json


samples = load_json("sample_calls.json")


@pytest.mark.parametrize(
    "sample",
    samples,
    ids=[sample["tool"] for sample in samples]
)
def test_sample_calls(client, sample):
    tool = sample["tool"]

    response = client.post(
        f"/tools/{tool}",
        json=sample["request"]
    )

    assert response.status_code == 200

    actual = response.json()
    expected = deepcopy(sample["response"])

    assert actual["ok"] is True

    if tool == "escalate_to_coach":
        assert actual["data"]["task"]["task_id"]

        actual["data"]["task"].pop("task_id")
        expected["data"]["task"].pop("task_id")

    if tool == "log_feedback":
        assert actual["data"]["feedback"]["feedback_id"]

        actual["data"]["feedback"].pop("feedback_id")
        expected["data"]["feedback"].pop("feedback_id")

    assert actual == expected