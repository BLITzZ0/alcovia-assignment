def test_health(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "running"}


def test_reset(client):
    response = client.post("/reset")
    assert response.json() == {"ok": True, "data": {}}


def test_tools(client):
    response = client.get("/tools")
    tools = response.json()

    assert len(tools) == 8

    for tool in tools:
        assert tool["name"]
        assert tool["description"]
        assert "parameters" in tool
        assert tool["parameters"]["type"] == "object"