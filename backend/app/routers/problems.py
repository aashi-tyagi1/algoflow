from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select, func
from app.core.dependencies import DB, CurrentUser
from app.models.problem import Problem, TestCase
from app.schemas import ProblemListItem, ProblemOut, TestCaseOut

router = APIRouter(prefix="/problems", tags=["problems"])


@router.get("", response_model=list[ProblemListItem])
async def list_problems(
    db: DB,
    difficulty: str | None = Query(None),
    topic: str | None = Query(None),
    search: str | None = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    stmt = select(Problem).where(Problem.is_active == True)  # noqa: E712
    if difficulty:
        stmt = stmt.where(func.lower(Problem.difficulty) == difficulty.lower())
    if search:
        stmt = stmt.where(Problem.title.ilike(f"%{search}%"))
    stmt = stmt.order_by(Problem.created_at)

    result = await db.execute(stmt)
    problems = result.scalars().all()

    # Cross-dialect topic filtering (works identically on Postgres JSON and SQLite JSON)
    if topic:
        topic_lower = topic.lower()
        problems = [
            p for p in problems
            if any(str(t).lower() == topic_lower for t in (p.topic_tags or []))
        ]

    return problems[offset : offset + limit]


@router.get("/topics/all")
async def list_topics(db: DB):
    result = await db.execute(
        select(Problem.topic_tags).where(Problem.is_active == True)  # noqa: E712
    )
    topics: set[str] = set()
    for (tags,) in result.all():
        for t in tags or []:
            topics.add(str(t))
    return {"topics": sorted(topics)}


@router.get("/{slug}", response_model=ProblemOut)
async def get_problem(slug: str, db: DB):
    result = await db.execute(select(Problem).where(Problem.slug == slug))
    problem = result.scalar_one_or_none()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem


@router.get("/{slug}/test-cases", response_model=list[TestCaseOut])
async def get_test_cases(slug: str, db: DB, current_user: CurrentUser):
    prob_result = await db.execute(select(Problem).where(Problem.slug == slug))
    problem = prob_result.scalar_one_or_none()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    tc_result = await db.execute(
        select(TestCase)
        .where(TestCase.problem_id == problem.id, TestCase.is_hidden == False)  # noqa: E712
        .order_by(TestCase.order_index)
    )
    return tc_result.scalars().all()
