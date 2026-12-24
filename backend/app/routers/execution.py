import json
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.dependencies import DB, CurrentUser
from app.core.redis import exec_state_key, get_redis
from app.execution.executor import execute_code
from app.models.submission import ExecutionRun, Submission
from app.schemas import ExecuteRequest, ExecuteResponse

router = APIRouter(prefix="/execution", tags=["execution"])


@router.post("/run", response_model=ExecuteResponse)
async def run_code(payload: ExecuteRequest, current_user: CurrentUser):
    """Run code in sandbox and optionally produce an execution trace."""
    result = await execute_code(
        code=payload.code,
        language=payload.language,
        input_data=payload.input_data,
        generate_trace=payload.generate_trace,
        problem_id=payload.problem_id,
    )
    return ExecuteResponse(**result)


@router.get("/trace/{run_id}")
async def get_trace(run_id: str, db: DB, current_user: CurrentUser):
    """Retrieve the saved execution trace from Redis cache or DB."""
    try:
        redis_client = await get_redis()
        cached = await redis_client.get(exec_state_key(run_id))
        if cached:
            data = json.loads(cached)
            return {"run_id": run_id, "trace": data.get("trace"), "status": data.get("status")}
    except Exception:
        pass

    result = await db.execute(
        select(ExecutionRun)
        .options(selectinload(ExecutionRun.steps))
        .where(ExecutionRun.id == run_id)
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(404, "Run not found")

    submission = await db.get(Submission, run.submission_id)
    if submission and submission.user_id != current_user.id:
        raise HTTPException(403, "Not your execution run")

    return {
        "run_id": run_id,
        "trace": run.trace_json,
        "steps": [
            {
                "step_index": s.step_index,
                "variables": s.variables_json,
                "data_structure": s.data_structure_json,
                "highlight_lines": s.highlight_lines,
                "event_type": s.event_type,
                "description": s.description,
            }
            for s in run.steps
        ],
    }
