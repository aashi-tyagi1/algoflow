# Import all models here so Alembic autogenerate can detect them
from app.models.user import User
from app.models.problem import Problem, TestCase
from app.models.submission import Submission, Attempt, ExecutionRun, ExecutionStep
from app.models.hint_session import HintSession, HintInteraction
from app.models.interview import Interview, InterviewQuestion, InterviewFeedback
from app.models.skill_profile import UserSkillProfile, Recommendation

__all__ = [
    "User",
    "Problem",
    "TestCase",
    "Submission",
    "Attempt",
    "ExecutionRun",
    "ExecutionStep",
    "HintSession",
    "HintInteraction",
    "Interview",
    "InterviewQuestion",
    "InterviewFeedback",
    "UserSkillProfile",
    "Recommendation",
]
