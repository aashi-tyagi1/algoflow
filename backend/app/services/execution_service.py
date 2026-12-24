"""
Execution & progress tracking services.
Bridges routers with the sandboxed executor and updates user analytics.
"""

from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.execution.executor import execute_code, run_submission
from app.models.problem import Problem
from app.models.skill_profile import UserSkillProfile
from app.models.submission import Attempt, Submission
from app.models.user import User

__all__ = ["execute_code", "run_submission", "record_submission_progress"]


async def record_submission_progress(
    db: AsyncSession,
    user: User,
    problem: Problem,
    accepted: bool,
    attempt_id: str | None = None,
) -> None:
    """
    Update user's solved count (only once per unique problem), streak,
    attempt outcome, and per-topic skill profiles.
    """
    now = datetime.now(timezone.utc)

    # Check whether the user had already solved this problem before this submission
    prior_accepted_result = await db.execute(
        select(Submission.id)
        .where(
            Submission.user_id == user.id,
            Submission.problem_id == problem.id,
            Submission.status == "accepted",
        )
        .limit(1)
    )
    already_solved = prior_accepted_result.scalar_one_or_none() is not None

    # Update attempt status if linked
    hints_used = 0
    if attempt_id:
        attempt = await db.get(Attempt, attempt_id)
        if attempt and attempt.user_id == user.id:
            hints_used = attempt.hints_requested
            if accepted:
                attempt.is_successful = True
                if not attempt.completed_at:
                    attempt.completed_at = now
                    started = attempt.started_at
                    if started.tzinfo is None:
                        started = started.replace(tzinfo=timezone.utc)
                    attempt.time_spent_seconds = max(0, int((now - started).total_seconds()))

    # Update user stats if accepted
    if accepted:
        if not already_solved:
            user.problems_solved += 1

        today = now.date()
        if user.last_active_date:
            last_dt = user.last_active_date
            last = last_dt.date() if hasattr(last_dt, "date") else last_dt
            delta = (today - last).days
            if delta == 1:
                user.current_streak += 1
            elif delta > 1:
                user.current_streak = 1
        else:
            user.current_streak = 1

        user.longest_streak = max(user.longest_streak, user.current_streak)
        user.last_active_date = now

    # Update per-topic skill profiles
    for topic in problem.topic_tags or []:
        result = await db.execute(
            select(UserSkillProfile).where(
                UserSkillProfile.user_id == user.id,
                UserSkillProfile.topic == topic,
            )
        )
        profile = result.scalar_one_or_none()
        if not profile:
            profile = UserSkillProfile(
                user_id=user.id,
                topic=topic,
                problems_attempted=0,
                problems_solved=0,
                success_rate=0.0,
                avg_hints_requested=0.0,
                avg_time_seconds=0.0,
            )
            db.add(profile)

        prev_attempts = profile.problems_attempted
        profile.problems_attempted = prev_attempts + 1
        if accepted and not already_solved:
            profile.problems_solved += 1

        profile.success_rate = (
            min(1.0, profile.problems_solved / profile.problems_attempted)
            if profile.problems_attempted > 0
            else 0.0
        )
        if hints_used > 0:
            profile.avg_hints_requested = (
                (profile.avg_hints_requested * prev_attempts) + hints_used
            ) / profile.problems_attempted
        profile.last_updated = now
