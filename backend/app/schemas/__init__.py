from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional


class UserRegister(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_-]+$")
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, max_length=100)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    email: str


class UserOut(BaseModel):
    id: str
    email: str
    username: str
    full_name: Optional[str]
    current_streak: int
    longest_streak: int
    problems_solved: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ProblemOut(BaseModel):
    id: str
    title: str
    slug: str
    difficulty: str
    topic_tags: list[str]
    statement: str
    constraints: str
    examples: list[dict]
    expected_time_complexity: Optional[str]
    expected_space_complexity: Optional[str]
    supported_languages: list[str]
    starter_code: dict
    acceptance_rate: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


class ProblemListItem(BaseModel):
    id: str
    title: str
    slug: str
    difficulty: str
    topic_tags: list[str]
    acceptance_rate: Optional[float]

    model_config = {"from_attributes": True}


class TestCaseOut(BaseModel):
    id: str
    input_data: str
    expected_output: str
    is_hidden: bool
    label: Optional[str]

    model_config = {"from_attributes": True}


class SubmissionCreate(BaseModel):
    problem_id: str
    code: str
    language: str = "python"
    attempt_id: Optional[str] = None


class SubmissionOut(BaseModel):
    id: str
    problem_id: str
    language: str
    status: str
    exec_time_ms: Optional[float]
    memory_kb: Optional[float]
    passed_test_cases: int
    total_test_cases: int
    error_message: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class HintRequest(BaseModel):
    attempt_id: str
    problem_id: str
    current_code: Optional[str] = None


class HintResponse(BaseModel):
    level: int
    hint: str
    is_final: bool
    next_level_available: bool


class ExecuteRequest(BaseModel):
    code: str
    language: str = "python"
    input_data: str = ""
    problem_id: Optional[str] = None
    generate_trace: bool = False


class ExecuteResponse(BaseModel):
    run_id: str
    stdout: str
    stderr: str
    exit_code: int
    exec_time_ms: float
    memory_kb: float
    status: str  # success | compilation_error | runtime_error | timeout | memory_exceeded | error
    trace: Optional[dict] = None


class AIRequest(BaseModel):
    message: str
    problem_id: Optional[str] = None
    code: Optional[str] = None
    language: str = "python"
    session_id: Optional[str] = None


class ExplainProblemRequest(BaseModel):
    problem_id: str
    level: str = "beginner"


class CodeReviewRequest(BaseModel):
    code: str
    language: str = "python"
    problem_id: Optional[str] = None
    execution_result: Optional[dict] = None


class ComplexityRequest(BaseModel):
    code: str
    language: str = "python"


class EdgeCasesRequest(BaseModel):
    code: str
    language: str = "python"
    problem_id: Optional[str] = None


class AIResponse(BaseModel):
    response: str
    agent: str
    session_id: str
    metadata: Optional[dict] = None


class InterviewStart(BaseModel):
    problem_id: str
    language: str = "python"


class InterviewMessage(BaseModel):
    message: str
    code: Optional[str] = None
    interview_id: Optional[str] = None


class InterviewEnd(BaseModel):
    final_code: Optional[str] = None


class SkillProfileOut(BaseModel):
    topic: str
    problems_attempted: int
    problems_solved: int
    success_rate: float
    avg_hints_requested: float

    model_config = {"from_attributes": True}


class AnalyticsDashboard(BaseModel):
    total_solved: int
    current_streak: int
    longest_streak: int
    topic_breakdown: list[SkillProfileOut]
    recent_submissions: list[SubmissionOut]
    recommendations: list[dict]
