import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_progressive_hints_flow(client: AsyncClient, auth_headers: dict):
    problem_id = (await client.get("/api/v1/problems/sum-two-numbers")).json()["id"]
    attempt_id = (
        await client.post(f"/api/v1/submissions/attempts?problem_id={problem_id}", headers=auth_headers)
    ).json()["attempt_id"]

    h1 = await client.post(
        "/api/v1/hints/request",
        headers=auth_headers,
        json={"attempt_id": attempt_id, "problem_id": problem_id},
    )
    assert h1.status_code == 200
    assert h1.json()["level"] == 1
    assert "standard input" in h1.json()["hint"]

    h2 = await client.post(
        "/api/v1/hints/request",
        headers=auth_headers,
        json={"attempt_id": attempt_id, "problem_id": problem_id},
    )
    assert h2.status_code == 200
    assert h2.json()["level"] == 2

    hist = await client.get(f"/api/v1/hints/{attempt_id}/history", headers=auth_headers)
    assert hist.status_code == 200
    assert hist.json()["current_level"] == 2
    assert len(hist.json()["hints"]) == 2


@pytest.mark.asyncio
async def test_interview_full_lifecycle(client: AsyncClient, auth_headers: dict):
    problem_id = (await client.get("/api/v1/problems/sum-two-numbers")).json()["id"]

    start = await client.post(
        "/api/v1/interviews",
        headers=auth_headers,
        json={"problem_id": problem_id, "language": "python"},
    )
    assert start.status_code == 201
    interview_id = start.json()["interview_id"]
    assert start.json()["opening_message"]

    msg = await client.post(
        f"/api/v1/interviews/{interview_id}/message",
        headers=auth_headers,
        json={"message": "I will read a and b and return a+b.", "code": "a, b = map(int, input().split())\nprint(a+b)"},
    )
    assert msg.status_code == 200
    assert msg.json()["response"]

    detail = await client.get(f"/api/v1/interviews/{interview_id}", headers=auth_headers)
    assert detail.status_code == 200
    assert len(detail.json()["transcript"]) == 3

    end = await client.post(
        f"/api/v1/interviews/{interview_id}/end",
        headers=auth_headers,
        json={"final_code": "a, b = map(int, input().split())\nprint(a+b)"},
    )
    assert end.status_code == 200
    assert end.json()["evaluation"]["overall_score"] > 0

    fb = await client.get(f"/api/v1/interviews/{interview_id}/feedback", headers=auth_headers)
    assert fb.status_code == 200
    assert fb.json()["overall_score"] > 0


@pytest.mark.asyncio
async def test_ai_and_analytics_endpoints(client: AsyncClient, auth_headers: dict):
    problem_id = (await client.get("/api/v1/problems/sum-two-numbers")).json()["id"]

    status = await client.get("/api/v1/ai/status")
    assert status.status_code == 200
    assert status.json()["mode"] == "offline_fallback"

    chat = await client.post(
        "/api/v1/ai/chat",
        headers=auth_headers,
        json={"message": "Give me a hint", "problem_id": problem_id},
    )
    assert chat.status_code == 200
    assert chat.json()["response"]

    explain = await client.post(
        "/api/v1/ai/explain-problem",
        headers=auth_headers,
        json={"problem_id": problem_id, "level": "beginner"},
    )
    assert explain.status_code == 200
    assert "objective" in explain.json()

    review = await client.post(
        "/api/v1/ai/review-code",
        headers=auth_headers,
        json={"code": "for i in range(n):\n  print(i)", "language": "python", "problem_id": problem_id},
    )
    assert review.status_code == 200
    assert "complexity" in review.json()

    comp = await client.post(
        "/api/v1/ai/analyze-complexity",
        headers=auth_headers,
        json={"code": "for i in range(n):\n  for j in range(n):\n    pass", "language": "python"},
    )
    assert comp.status_code == 200
    assert comp.json()["time_complexity"] == "O(n^2)"

    edges = await client.post(
        "/api/v1/ai/generate-edge-cases",
        headers=auth_headers,
        json={"code": "print(1)", "language": "python", "problem_id": problem_id},
    )
    assert edges.status_code == 200
    assert len(edges.json()["edge_cases"]) >= 1

    # Analytics dashboard & recommendations
    recs = await client.post("/api/v1/analytics/refresh-recommendations", headers=auth_headers)
    assert recs.status_code == 200
    assert recs.json()["generated"] >= 1

    dash = await client.get("/api/v1/analytics/dashboard", headers=auth_headers)
    assert dash.status_code == 200
    assert len(dash.json()["recommendations"]) >= 1

    insights = await client.get("/api/v1/analytics/insights", headers=auth_headers)
    assert insights.status_code == 200
    assert "summary" in insights.json()
