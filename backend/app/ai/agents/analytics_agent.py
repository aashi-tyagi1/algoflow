"""Analytics Agent — generates personalized recommendations and insights."""

from __future__ import annotations
import json
import re
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.llm import get_llm_client
from app.models.problem import Problem
from app.models.skill_profile import Recommendation


async def generate_recommendations(
    user_id: str,
    skill_profiles: list[dict],
    db: AsyncSession,
) -> list[dict]:
    """Use AI (or deterministic weak-topic matching) to generate problem recommendations."""
    all_problems_result = await db.execute(
        select(Problem).where(Problem.is_active == True)  # noqa: E712
    )
    all_problems = all_problems_result.scalars().all()

    if not skill_profiles:
        easy_problems = [p for p in all_problems if p.difficulty == "easy"][:5]
        recs = []
        for p in easy_problems:
            reason = "Start with foundational problems to build your momentum and streak."
            rec = Recommendation(
                user_id=user_id,
                problem_id=p.id,
                reason=reason,
                weak_topic=(p.topic_tags or [None])[0],
            )
            db.add(rec)
            recs.append({
                "problem_id": p.id,
                "title": p.title,
                "slug": p.slug,
                "difficulty": p.difficulty,
                "reason": reason,
                "weak_topic": rec.weak_topic,
            })
        await db.flush()
        return recs

    llm = get_llm_client()
    recommendations_data = {"recommendations": []}

    if llm.is_configured():
        prompt = f"""You are a personalized DSA learning advisor.

Student's skill profile:
{json.dumps(skill_profiles, indent=2)}

Based on this data, identify:
1. The 2 weakest topics (low success_rate or high avg_hints)
2. Topics ready for advancement (high success_rate)
3. The optimal next difficulty level per topic

Return JSON:
{{
  "weak_topics": ["topic1", "topic2"],
  "ready_for_advancement": ["topic3"],
  "recommendations": [
    {{
      "topic": "binary_search",
      "difficulty": "medium",
      "reason": "Focus on boundary conditions.",
      "priority": "high"
    }}
  ]
}}

Return ONLY valid JSON."""

        try:
            response = await llm.generate(prompt)
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                recommendations_data = json.loads(match.group())
        except Exception:
            pass

    # Fallback: sort topics by lowest success_rate and recommend matching problems
    if not recommendations_data.get("recommendations"):
        sorted_profiles = sorted(skill_profiles, key=lambda x: x.get("success_rate", 0.0))
        recommendations_data["recommendations"] = [
            {
                "topic": p["topic"],
                "difficulty": "easy" if p.get("success_rate", 0) < 0.5 else "medium",
                "reason": f"Your success rate in {p['topic'].replace('_', ' ')} is {round(p.get('success_rate', 0) * 100)}%. Practicing another {p['topic'].replace('_', ' ')} problem will strengthen this area.",
            }
            for p in sorted_profiles[:3]
        ]

    recs = []
    used_ids: set[str] = set()
    for rec_item in recommendations_data.get("recommendations", [])[:5]:
        topic = rec_item.get("topic")
        difficulty = rec_item.get("difficulty", "medium")

        # Cross-dialect JSON tag match (works on Postgres JSON and SQLite JSON)
        match_problem = next(
            (
                p for p in all_problems
                if p.id not in used_ids
                and topic in (p.topic_tags or [])
                and p.difficulty == difficulty
            ),
            None,
        ) or next(
            (p for p in all_problems if p.id not in used_ids and topic in (p.topic_tags or [])),
            None,
        )

        if match_problem:
            used_ids.add(match_problem.id)
            rec = Recommendation(
                user_id=user_id,
                problem_id=match_problem.id,
                reason=rec_item.get("reason", "Recommended based on your performance"),
                weak_topic=topic,
            )
            db.add(rec)
            recs.append({
                "problem_id": match_problem.id,
                "title": match_problem.title,
                "slug": match_problem.slug,
                "difficulty": match_problem.difficulty,
                "reason": rec.reason,
                "weak_topic": topic,
            })

    await db.flush()
    return recs


async def analyze_performance_patterns(skill_profiles: list[dict]) -> dict:
    """Generate human-readable performance insights."""
    llm = get_llm_client()

    if llm.is_configured() and skill_profiles:
        prompt = f"""Analyze this DSA student's performance data and generate insights:

{json.dumps(skill_profiles, indent=2)}

Return JSON:
{{
  "summary": "One paragraph summary of overall performance",
  "strongest_areas": ["topic1"],
  "weakest_areas": ["topic2"],
  "patterns": ["pattern 1"],
  "encouragement": "Personalized motivational message",
  "next_milestone": "What to aim for next"
}}"""

        try:
            response = await llm.generate(prompt)
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
        except Exception:
            pass

    if not skill_profiles:
        return {
            "summary": "You haven't submitted any problems yet. Start with an Easy problem to build your skill profile.",
            "strongest_areas": [],
            "weakest_areas": [],
            "patterns": [],
            "encouragement": "Every expert was once a beginner. Solve your first problem today!",
            "next_milestone": "Solve 3 easy problems to unlock personalized topic trends.",
        }

    sorted_by_rate = sorted(skill_profiles, key=lambda x: x.get("success_rate", 0.0), reverse=True)
    strongest = [p["topic"] for p in sorted_by_rate[:2] if p.get("success_rate", 0) >= 0.5]
    weakest = [p["topic"] for p in reversed(sorted_by_rate[-2:]) if p.get("success_rate", 0) < 0.8]

    return {
        "summary": f"You've practiced across {len(skill_profiles)} topic(s). Focus on converting attempts in your lower-rate areas into accepted solutions without extra hints.",
        "strongest_areas": strongest,
        "weakest_areas": weakest,
        "patterns": [
            f"Most practiced topic: {max(skill_profiles, key=lambda x: x.get('problems_attempted', 0))['topic'].replace('_', ' ')}",
        ],
        "encouragement": "Steady daily practice builds pattern recognition faster than cramming. Keep going!",
        "next_milestone": f"Improve success rate in {weakest[0].replace('_', ' ')}" if weakest else "Attempt a Medium or Hard problem next.",
    }
