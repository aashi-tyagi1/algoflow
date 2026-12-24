import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_filter_and_get_problem(client: AsyncClient, auth_headers: dict):
    res = await client.get("/api/v1/problems")
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 1
    assert items[0]["slug"] == "sum-two-numbers"

    # Filter by topic
    by_topic = await client.get("/api/v1/problems?topic=arrays")
    assert by_topic.status_code == 200
    assert len(by_topic.json()) == 1

    miss_topic = await client.get("/api/v1/problems?topic=graphs")
    assert miss_topic.status_code == 200
    assert len(miss_topic.json()) == 0

    # Topics endpoint
    topics = await client.get("/api/v1/problems/topics/all")
    assert topics.status_code == 200
    assert "arrays" in topics.json()["topics"]

    # Detail
    detail = await client.get("/api/v1/problems/sum-two-numbers")
    assert detail.status_code == 200
    assert detail.json()["title"] == "Sum Two Numbers"

    # Public test cases only
    tcs = await client.get("/api/v1/problems/sum-two-numbers/test-cases", headers=auth_headers)
    assert tcs.status_code == 200
    assert len(tcs.json()) == 1
    assert tcs.json()[0]["is_hidden"] is False
