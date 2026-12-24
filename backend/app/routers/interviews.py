from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.dependencies import DB, CurrentUser
from app.models.interview import Interview, InterviewFeedback
from app.models.problem import Problem
from app.schemas import InterviewEnd, InterviewMessage, InterviewStart
from app.ai.agents.interview_agent import conduct_interview, evaluate_interview

router = APIRouter(prefix="/interviews", tags=["interviews"])


@router.post("", status_code=201)
async def start_interview(payload: InterviewStart, db: DB, current_user: CurrentUser):
    problem = await db.get(Problem, payload.problem_id)
    if not problem:
        raise HTTPException(404, "Problem not found")

    interview = Interview(
        user_id=current_user.id,
        problem_id=payload.problem_id,
        language=payload.language,
        transcript_json=[],
    )
    db.add(interview)
    await db.flush()

    opening = await conduct_interview(
        interview_id=interview.id,
        problem={"title": problem.title, "statement": problem.statement, "difficulty": problem.difficulty},
        transcript=[],
        message="__START__",
        code=None,
    )

    interview.transcript_json = [
        {"role": "interviewer", "content": opening, "ts": datetime.now(timezone.utc).isoformat()}
    ]
    return {
        "interview_id": interview.id,
        "problem_id": problem.id,
        "problem_title": problem.title,
        "problem_slug": problem.slug,
        "opening_message": opening,
    }


@router.get("")
async def list_interviews(db: DB, current_user: CurrentUser, limit: int = Query(20, ge=1, le=50)):
    result = await db.execute(
        select(Interview)
        .options(selectinload(Interview.feedback))
        .where(Interview.user_id == current_user.id)
        .order_by(Interview.started_at.desc())
        .limit(limit)
    )
    interviews = result.scalars().all()

    prob_ids = list({i.problem_id for i in interviews})
    prob_map: dict[str, Problem] = {}
    if prob_ids:
        prob_result = await db.execute(select(Problem).where(Problem.id.in_(prob_ids)))
        prob_map = {p.id: p for p in prob_result.scalars().all()}

    return [
        {
            "id": i.id,
            "problem_id": i.problem_id,
            "problem_title": prob_map[i.problem_id].title if i.problem_id in prob_map else "Problem",
            "problem_difficulty": prob_map[i.problem_id].difficulty if i.problem_id in prob_map else "medium",
            "language": i.language,
            "status": i.status,
            "overall_score": i.feedback.overall_score if i.feedback else None,
            "started_at": i.started_at,
            "ended_at": i.ended_at,
        }
        for i in interviews
    ]


@router.get("/{interview_id}")
async def get_interview(interview_id: str, db: DB, current_user: CurrentUser):
    result = await db.execute(
        select(Interview)
        .options(selectinload(Interview.feedback))
        .where(Interview.id == interview_id)
    )
    interview = result.scalar_one_or_none()
    if not interview or interview.user_id != current_user.id:
        raise HTTPException(404, "Interview not found")

    problem = await db.get(Problem, interview.problem_id)
    feedback_data = None
    if interview.feedback:
        f = interview.feedback
        feedback_data = {
            "overall_score": f.overall_score,
            "problem_solving": f.problem_solving,
            "dsa_knowledge": f.dsa_knowledge,
            "communication": f.communication,
            "complexity_analysis": f.complexity_analysis,
            "debugging": f.debugging,
            "strengths": f.strengths,
            "weaknesses": f.weaknesses,
            "recommendation": f.recommendation,
        }

    return {
        "id": interview.id,
        "problem_id": interview.problem_id,
        "problem_title": problem.title if problem else "Problem",
        "problem_slug": problem.slug if problem else "",
        "problem_difficulty": problem.difficulty if problem else "medium",
        "problem_statement": problem.statement if problem else "",
        "starter_code": problem.starter_code if problem else {},
        "language": interview.language,
        "status": interview.status,
        "transcript": interview.transcript_json or [],
        "final_code": interview.final_code,
        "started_at": interview.started_at,
        "ended_at": interview.ended_at,
        "feedback": feedback_data,
    }


@router.post("/{interview_id}/message")
async def send_message(interview_id: str, payload: InterviewMessage, db: DB, current_user: CurrentUser):
    interview = await db.get(Interview, interview_id)
    if not interview or interview.user_id != current_user.id:
        raise HTTPException(403, "Not your interview")
    if interview.status != "in_progress":
        raise HTTPException(400, "Interview already ended")

    problem = await db.get(Problem, interview.problem_id)

    updated_transcript = [
        *(interview.transcript_json or []),
        {
            "role": "candidate",
            "content": payload.message,
            "code": payload.code,
            "ts": datetime.now(timezone.utc).isoformat(),
        },
    ]

    response = await conduct_interview(
        interview_id=interview_id,
        problem={
            "title": problem.title if problem else "Problem",
            "statement": problem.statement if problem else "",
            "difficulty": problem.difficulty if problem else "medium",
        },
        transcript=updated_transcript,
        message=payload.message,
        code=payload.code,
    )

    interview.transcript_json = [
        *updated_transcript,
        {"role": "interviewer", "content": response, "ts": datetime.now(timezone.utc).isoformat()},
    ]
    if payload.code:
        interview.final_code = payload.code
    return {"response": response}


@router.post("/{interview_id}/end")
async def end_interview(
    interview_id: str,
    db: DB,
    current_user: CurrentUser,
    payload: InterviewEnd | None = None,
):
    interview = await db.get(Interview, interview_id)
    if not interview or interview.user_id != current_user.id:
        raise HTTPException(403, "Not your interview")

    existing_fb_result = await db.execute(
        select(InterviewFeedback).where(InterviewFeedback.interview_id == interview_id)
    )
    existing_fb = existing_fb_result.scalar_one_or_none()
    if existing_fb:
        return {
            "feedback_id": existing_fb.id,
            "evaluation": {
                "overall_score": existing_fb.overall_score,
                "problem_solving": existing_fb.problem_solving,
                "dsa_knowledge": existing_fb.dsa_knowledge,
                "communication": existing_fb.communication,
                "complexity_analysis": existing_fb.complexity_analysis,
                "debugging": existing_fb.debugging,
                "strengths": existing_fb.strengths,
                "weaknesses": existing_fb.weaknesses,
                "recommendation": existing_fb.recommendation,
            },
        }

    final_code = payload.final_code if payload else interview.final_code
    interview.status = "completed"
    interview.ended_at = datetime.now(timezone.utc)
    if final_code:
        interview.final_code = final_code

    problem = await db.get(Problem, interview.problem_id)

    evaluation = await evaluate_interview(
        transcript=interview.transcript_json or [],
        problem={
            "title": problem.title if problem else "Problem",
            "difficulty": problem.difficulty if problem else "medium",
        },
        final_code=final_code,
    )

    feedback = InterviewFeedback(
        interview_id=interview_id,
        overall_score=float(evaluation.get("overall_score", 0)),
        problem_solving=float(evaluation.get("problem_solving", 0)),
        dsa_knowledge=float(evaluation.get("dsa_knowledge", 0)),
        communication=float(evaluation.get("communication", 0)),
        complexity_analysis=float(evaluation.get("complexity_analysis", 0)),
        debugging=float(evaluation.get("debugging", 0)),
        strengths=evaluation.get("strengths"),
        weaknesses=evaluation.get("weaknesses"),
        recommendation=evaluation.get("recommendation"),
    )
    db.add(feedback)
    await db.flush()

    return {"feedback_id": feedback.id, "evaluation": evaluation}


@router.get("/{interview_id}/feedback")
async def get_feedback(interview_id: str, db: DB, current_user: CurrentUser):
    interview = await db.get(Interview, interview_id)
    if not interview or interview.user_id != current_user.id:
        raise HTTPException(403, "Not your interview")

    result = await db.execute(
        select(InterviewFeedback).where(InterviewFeedback.interview_id == interview_id)
    )
    feedback = result.scalar_one_or_none()
    if not feedback:
        raise HTTPException(404, "Feedback not generated yet")

    return {
        "overall_score": feedback.overall_score,
        "problem_solving": feedback.problem_solving,
        "dsa_knowledge": feedback.dsa_knowledge,
        "communication": feedback.communication,
        "complexity_analysis": feedback.complexity_analysis,
        "debugging": feedback.debugging,
        "strengths": feedback.strengths,
        "weaknesses": feedback.weaknesses,
        "recommendation": feedback.recommendation,
    }
