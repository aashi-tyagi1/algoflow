from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from app.core.dependencies import DB, CurrentUser
from app.models.problem import Problem, TestCase
from app.models.submission import Attempt, Submission
from app.schemas import SubmissionCreate, SubmissionOut
from app.services.execution_service import record_submission_progress, run_submission

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("", response_model=SubmissionOut, status_code=201)
async def create_submission(payload: SubmissionCreate, db: DB, current_user: CurrentUser):
    prob = await db.get(Problem, payload.problem_id)
    if not prob:
        raise HTTPException(404, "Problem not found")

    tc_result = await db.execute(
        select(TestCase)
        .where(TestCase.problem_id == payload.problem_id)
        .order_by(TestCase.order_index)
    )
    test_cases = tc_result.scalars().all()

    judge_result = await run_submission(
        code=payload.code,
        language=payload.language,
        test_cases=[{"input": tc.input_data, "expected": tc.expected_output} for tc in test_cases],
    )

    # Update stats & skill profiles before persisting the new submission row
    # so `already_solved` check sees only prior submissions.
    await record_submission_progress(
        db=db,
        user=current_user,
        problem=prob,
        accepted=judge_result["status"] == "accepted",
        attempt_id=payload.attempt_id,
    )

    submission = Submission(
        user_id=current_user.id,
        problem_id=payload.problem_id,
        attempt_id=payload.attempt_id,
        code=payload.code,
        language=payload.language,
        status=judge_result["status"],
        exec_time_ms=judge_result.get("exec_time_ms"),
        memory_kb=judge_result.get("memory_kb"),
        passed_test_cases=judge_result["passed"],
        total_test_cases=judge_result["total"],
        error_message=judge_result.get("error_message"),
    )
    db.add(submission)
    await db.flush()
    return submission


@router.get("", response_model=list[SubmissionOut])
async def list_submissions(
    db: DB,
    current_user: CurrentUser,
    problem_id: str | None = None,
    limit: int = Query(20, ge=1, le=100),
):
    stmt = select(Submission).where(Submission.user_id == current_user.id)
    if problem_id:
        stmt = stmt.where(Submission.problem_id == problem_id)
    stmt = stmt.order_by(Submission.created_at.desc()).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{submission_id}", response_model=SubmissionOut)
async def get_submission(submission_id: str, db: DB, current_user: CurrentUser):
    sub = await db.get(Submission, submission_id)
    if not sub or sub.user_id != current_user.id:
        raise HTTPException(404, "Submission not found")
    return sub


# ── Attempt management ──────────────────────────────────────────────

@router.post("/attempts", status_code=201)
async def start_attempt(problem_id: str, db: DB, current_user: CurrentUser):
    prob = await db.get(Problem, problem_id)
    if not prob:
        raise HTTPException(404, "Problem not found")
    attempt = Attempt(user_id=current_user.id, problem_id=problem_id)
    db.add(attempt)
    await db.flush()
    return {"attempt_id": attempt.id, "problem_id": problem_id, "started_at": attempt.started_at}


@router.patch("/attempts/{attempt_id}/complete")
async def complete_attempt(attempt_id: str, db: DB, current_user: CurrentUser):
    attempt = await db.get(Attempt, attempt_id)
    if not attempt or attempt.user_id != current_user.id:
        raise HTTPException(404, "Attempt not found")
    now = datetime.now(timezone.utc)
    attempt.completed_at = now
    started = attempt.started_at
    if started.tzinfo is None:
        started = started.replace(tzinfo=timezone.utc)
    attempt.time_spent_seconds = max(0, int((now - started).total_seconds()))
    return {"status": "completed", "time_spent_seconds": attempt.time_spent_seconds}
