import uuid
from fastapi import APIRouter, HTTPException
from app.core.config import settings
from app.core.dependencies import CurrentUser, DB
from app.ai.orchestrator import run_ai_orchestrator
from app.models.problem import Problem
from app.schemas import (
    AIRequest,
    AIResponse,
    CodeReviewRequest,
    ComplexityRequest,
    EdgeCasesRequest,
    ExplainProblemRequest,
)

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/status")
async def ai_status():
    return {
        "provider": settings.LLM_PROVIDER,
        "configured": settings.has_llm_key,
        "mode": "live" if settings.has_llm_key else "offline_fallback",
    }


@router.post("/chat", response_model=AIResponse)
async def ai_chat(payload: AIRequest, db: DB, current_user: CurrentUser):
    session_id = payload.session_id or str(uuid.uuid4())
    problem_dict: dict = {"title": "", "statement": "", "constraints": ""}
    if payload.problem_id:
        prob = await db.get(Problem, payload.problem_id)
        if prob:
            problem_dict = {
                "title": prob.title,
                "statement": prob.statement,
                "constraints": prob.constraints,
                "difficulty": prob.difficulty,
                "topic_tags": prob.topic_tags,
                "hints_meta": prob.hints_meta,
                "expected_time_complexity": prob.expected_time_complexity,
                "expected_space_complexity": prob.expected_space_complexity,
            }

    full_response = ""
    agent_used = "chat_agent"
    metadata: dict = {}

    async for chunk in run_ai_orchestrator(
        user_id=current_user.id,
        session_id=session_id,
        intent=_detect_intent(payload.message),
        payload={
            "message": payload.message,
            "problem": problem_dict,
            "code": payload.code,
            "language": payload.language,
        },
    ):
        if chunk["type"] == "chunk":
            full_response += chunk["content"]
        elif chunk["type"] == "done":
            agent_used = chunk.get("metadata", {}).get("agent", "chat_agent")
            metadata = chunk.get("metadata", {})
        elif chunk["type"] == "error":
            raise HTTPException(500, detail=chunk["content"])

    return AIResponse(
        response=full_response,
        agent=agent_used,
        session_id=session_id,
        metadata=metadata,
    )


@router.post("/explain-problem")
async def explain_problem(payload: ExplainProblemRequest, db: DB, current_user: CurrentUser):
    from app.ai.agents.problem_agent import understand_problem
    problem = await db.get(Problem, payload.problem_id)
    if not problem:
        raise HTTPException(404, "Problem not found")
    return await understand_problem(
        problem={
            "title": problem.title,
            "statement": problem.statement,
            "constraints": problem.constraints,
            "difficulty": problem.difficulty,
            "topic_tags": problem.topic_tags,
            "expected_time_complexity": problem.expected_time_complexity,
            "expected_space_complexity": problem.expected_space_complexity,
        },
        level=payload.level,
    )


@router.post("/review-code")
async def code_review(payload: CodeReviewRequest, db: DB, current_user: CurrentUser):
    from app.ai.agents.code_review_agent import review_code
    problem_dict: dict = {}
    if payload.problem_id:
        p = await db.get(Problem, payload.problem_id)
        if p:
            problem_dict = {
                "title": p.title,
                "constraints": p.constraints,
                "expected_time_complexity": p.expected_time_complexity,
                "expected_space_complexity": p.expected_space_complexity,
            }
    return await review_code(
        code=payload.code,
        language=payload.language,
        problem=problem_dict,
        execution_result=payload.execution_result,
    )


@router.post("/analyze-complexity")
async def complexity_analysis(payload: ComplexityRequest, current_user: CurrentUser):
    from app.ai.agents.code_review_agent import analyze_complexity
    return await analyze_complexity(code=payload.code, language=payload.language)


@router.post("/generate-edge-cases")
async def generate_edge_cases(payload: EdgeCasesRequest, db: DB, current_user: CurrentUser):
    from app.ai.agents.problem_agent import generate_edge_cases as gen_edges
    problem_dict: dict = {}
    if payload.problem_id:
        p = await db.get(Problem, payload.problem_id)
        if p:
            problem_dict = {
                "title": p.title,
                "statement": p.statement,
                "constraints": p.constraints,
            }
    return {
        "edge_cases": await gen_edges(
            problem=problem_dict,
            code=payload.code,
            language=payload.language,
        )
    }


def _detect_intent(message: str) -> str:
    lower = message.lower()
    if any(w in lower for w in ["hint", "help me", "stuck", "nudge"]):
        return "hint"
    if any(w in lower for w in ["review", "check my code", "is my code correct"]):
        return "code_review"
    if any(w in lower for w in ["complexity", "time complexity", "big o"]):
        return "complexity"
    if any(w in lower for w in ["explain", "understand", "what does"]):
        return "explain_problem"
    return "message"
