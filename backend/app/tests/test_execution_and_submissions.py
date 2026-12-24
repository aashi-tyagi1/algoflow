import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_run_python_with_trace(client: AsyncClient, auth_headers: dict):
    res = await client.post(
        "/api/v1/execution/run",
        headers=auth_headers,
        json={
            "code": "nums = [2, 7, 11]\ntotal = 0\nfor i in range(len(nums)):\n    total += nums[i]\nprint(total)\n",
            "language": "python",
            "input_data": "",
            "generate_trace": True,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["stdout"].strip() == "20"
    assert data["trace"] is not None
    assert len(data["trace"]["steps"]) >= 3


@pytest.mark.asyncio
async def test_submission_updates_stats_once_per_problem(client: AsyncClient, auth_headers: dict):
    prob_res = await client.get("/api/v1/problems/sum-two-numbers")
    problem_id = prob_res.json()["id"]

    # Start attempt
    att_res = await client.post(
        f"/api/v1/submissions/attempts?problem_id={problem_id}",
        headers=auth_headers,
    )
    assert att_res.status_code == 201
    attempt_id = att_res.json()["attempt_id"]

    # Wrong answer submission
    wa = await client.post(
        "/api/v1/submissions",
        headers=auth_headers,
        json={
            "problem_id": problem_id,
            "attempt_id": attempt_id,
            "language": "python",
            "code": "print(999)\n",
        },
    )
    assert wa.status_code == 201
    assert wa.json()["status"] == "wrong_answer"
    assert wa.json()["passed_test_cases"] == 0

    # First accepted submission
    ac1 = await client.post(
        "/api/v1/submissions",
        headers=auth_headers,
        json={
            "problem_id": problem_id,
            "attempt_id": attempt_id,
            "language": "python",
            "code": "a, b = map(int, input().split())\nprint(a + b)\n",
        },
    )
    assert ac1.status_code == 201
    assert ac1.json()["status"] == "accepted"
    assert ac1.json()["passed_test_cases"] == 2

    # Second accepted submission should NOT double-count problems_solved
    ac2 = await client.post(
        "/api/v1/submissions",
        headers=auth_headers,
        json={
            "problem_id": problem_id,
            "language": "python",
            "code": "a, b = map(int, input().split())\nprint(b + a)\n",
        },
    )
    assert ac2.status_code == 201
    assert ac2.json()["status"] == "accepted"

    me = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert me.json()["problems_solved"] == 1
    assert me.json()["current_streak"] == 1
