from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.dependencies import DB, CurrentUser
from app.core.redis import get_redis
from app.models.hint_session import HintSession, HintInteraction
from app.models.submission import Attempt
from app.models.problem import Problem
from app.schemas import HintRequest, HintResponse
from app.ai.agents.hint_agent import generate_hint

router = APIRouter(prefix="/hints", tags=["hints"])


@router.post("/request", response_model=HintResponse)
async def request_hint(payload: HintRequest, db: DB, current_user: CurrentUser):
    attempt = await db.get(Attempt, payload.attempt_id)
    if not attempt or attempt.user_id != current_user.id:
        raise HTTPException(403, "Not your attempt")

    session_result = await db.execute(
        select(HintSession)
        .options(selectinload(HintSession.interactions))
        .where(HintSession.attempt_id == payload.attempt_id)
    )
    session = session_result.scalar_one_or_none()
    if not session:
        session = HintSession(attempt_id=payload.attempt_id)
        db.add(session)
        await db.flush()
        previous_interactions: list[HintInteraction] = []
    else:
        previous_interactions = list(session.interactions)

    if session.current_level >= session.max_level:
        raise HTTPException(400, "All hints already revealed")

    next_level = session.current_level + 1

    problem = await db.get(Problem, payload.problem_id)
    if not problem:
        raise HTTPException(404, "Problem not found")

    redis_client = None
    try:
        redis_client = await get_redis()
    except Exception:
        pass

    hint_text = await generate_hint(
        problem={
            "title": problem.title,
            "statement": problem.statement,
            "hints_meta": problem.hints_meta,
        },
        level=next_level,
        current_code=payload.current_code,
        previous_hints=[{"level": i.level, "text": i.hint_text} for i in previous_interactions],
        redis=redis_client,
        session_id=payload.attempt_id,
    )

    interaction = HintInteraction(session_id=session.id, level=next_level, hint_text=hint_text)
    db.add(interaction)
    session.current_level = next_level
    attempt.hints_requested += 1
    attempt.max_hint_level = max(attempt.max_hint_level, next_level)
    await db.flush()

    return HintResponse(
        level=next_level,
        hint=hint_text,
        is_final=next_level >= session.max_level,
        next_level_available=next_level < session.max_level,
    )


@router.get("/{attempt_id}/history")
async def get_hint_history(attempt_id: str, db: DB, current_user: CurrentUser):
    attempt = await db.get(Attempt, attempt_id)
    if not attempt or attempt.user_id != current_user.id:
        raise HTTPException(403, "Not your attempt")

    session_result = await db.execute(
        select(HintSession)
        .options(selectinload(HintSession.interactions))
        .where(HintSession.attempt_id == attempt_id)
    )
    session = session_result.scalar_one_or_none()
    if not session:
        return {"hints": [], "current_level": 0, "max_level": 5}

    return {
        "hints": [
            {"level": i.level, "text": i.hint_text, "requested_at": i.requested_at}
            for i in session.interactions
        ],
        "current_level": session.current_level,
        "max_level": session.max_level,
    }
