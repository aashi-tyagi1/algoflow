from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from app.core.dependencies import DB, CurrentUser
from app.models.problem import Problem
from app.models.skill_profile import Recommendation, UserSkillProfile
from app.models.submission import Submission
from app.schemas import AnalyticsDashboard, SkillProfileOut, SubmissionOut
from app.ai.agents.analytics_agent import analyze_performance_patterns, generate_recommendations

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard", response_model=AnalyticsDashboard)
async def get_dashboard(db: DB, current_user: CurrentUser):
    recent_result = await db.execute(
        select(Submission)
        .where(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.desc())
        .limit(10)
    )
    recent_submissions = recent_result.scalars().all()

    skill_result = await db.execute(
        select(UserSkillProfile)
        .where(UserSkillProfile.user_id == current_user.id)
        .order_by(UserSkillProfile.success_rate.desc())
    )
    topic_breakdown = skill_result.scalars().all()

    rec_result = await db.execute(
        select(Recommendation)
        .where(Recommendation.user_id == current_user.id, Recommendation.is_dismissed == False)  # noqa: E712
        .order_by(Recommendation.generated_at.desc())
        .limit(5)
    )
    recs = rec_result.scalars().all()

    prob_ids = list({r.problem_id for r in recs})
    prob_map: dict[str, Problem] = {}
    if prob_ids:
        prob_result = await db.execute(select(Problem).where(Problem.id.in_(prob_ids)))
        prob_map = {p.id: p for p in prob_result.scalars().all()}

    recommendations = [
        {
            "id": r.id,
            "problem_id": r.problem_id,
            "title": prob_map[r.problem_id].title if r.problem_id in prob_map else "Problem",
            "slug": prob_map[r.problem_id].slug if r.problem_id in prob_map else "",
            "difficulty": prob_map[r.problem_id].difficulty if r.problem_id in prob_map else "medium",
            "reason": r.reason,
            "weak_topic": r.weak_topic,
        }
        for r in recs
    ]

    return AnalyticsDashboard(
        total_solved=current_user.problems_solved,
        current_streak=current_user.current_streak,
        longest_streak=current_user.longest_streak,
        topic_breakdown=[SkillProfileOut.model_validate(t) for t in topic_breakdown],
        recent_submissions=[SubmissionOut.model_validate(s) for s in recent_submissions],
        recommendations=recommendations,
    )


@router.get("/topic-breakdown")
async def get_topic_breakdown(db: DB, current_user: CurrentUser):
    result = await db.execute(
        select(UserSkillProfile).where(UserSkillProfile.user_id == current_user.id)
    )
    profiles = result.scalars().all()
    return [
        {
            "topic": p.topic,
            "problems_attempted": p.problems_attempted,
            "problems_solved": p.problems_solved,
            "success_rate": round(p.success_rate * 100, 1),
            "avg_hints": round(p.avg_hints_requested, 1),
        }
        for p in profiles
    ]


@router.get("/insights")
async def get_insights(db: DB, current_user: CurrentUser):
    result = await db.execute(
        select(UserSkillProfile).where(UserSkillProfile.user_id == current_user.id)
    )
    profiles = result.scalars().all()
    return await analyze_performance_patterns(
        [
            {
                "topic": p.topic,
                "problems_attempted": p.problems_attempted,
                "problems_solved": p.problems_solved,
                "success_rate": p.success_rate,
                "avg_hints": p.avg_hints_requested,
            }
            for p in profiles
        ]
    )


@router.post("/refresh-recommendations")
async def refresh_recommendations(db: DB, current_user: CurrentUser):
    skill_result = await db.execute(
        select(UserSkillProfile).where(UserSkillProfile.user_id == current_user.id)
    )
    profiles = skill_result.scalars().all()

    new_recs = await generate_recommendations(
        user_id=current_user.id,
        skill_profiles=[
            {
                "topic": p.topic,
                "success_rate": p.success_rate,
                "avg_hints": p.avg_hints_requested,
                "problems_solved": p.problems_solved,
            }
            for p in profiles
        ],
        db=db,
    )
    return {"generated": len(new_recs), "recommendations": new_recs}


@router.post("/recommendations/{rec_id}/dismiss")
async def dismiss_recommendation(rec_id: str, db: DB, current_user: CurrentUser):
    rec = await db.get(Recommendation, rec_id)
    if not rec or rec.user_id != current_user.id:
        raise HTTPException(404, "Recommendation not found")
    rec.is_dismissed = True
    await db.flush()
    return {"status": "dismissed"}


@router.get("/submission-history")
async def submission_history(db: DB, current_user: CurrentUser, days: int = Query(30, ge=1, le=365)):
    since = datetime.now(timezone.utc) - timedelta(days=days)
    result = await db.execute(
        select(Submission)
        .where(Submission.user_id == current_user.id, Submission.created_at >= since)
        .order_by(Submission.created_at.asc())
    )
    submissions = result.scalars().all()
    return [
        {
            "date": s.created_at.date().isoformat(),
            "status": s.status,
            "problem_id": s.problem_id,
            "exec_time_ms": s.exec_time_ms,
        }
        for s in submissions
    ]
