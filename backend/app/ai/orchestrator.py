"""
LangGraph AI Orchestrator

Routes incoming requests via a LangGraph StateGraph to the appropriate
specialized agent and streams responses back to the HTTP/WebSocket caller.
"""

from __future__ import annotations
from typing import AsyncGenerator, TypedDict, Any

from app.ai.llm import get_llm_client


class AlgoFlowState(TypedDict, total=False):
    user_id: str
    session_id: str
    intent: str
    problem: dict[str, Any]
    code: str
    language: str
    hint_level: int
    previous_hints: list[dict[str, Any]]
    level: str
    message: str
    execution_result: dict[str, Any] | None
    agent: str
    content: str
    metadata: dict[str, Any]


INTENT_MAP = {
    "explain_problem": "problem_agent",
    "hint": "hint_agent",
    "code_review": "code_review_agent",
    "complexity": "code_review_agent",
    "interview": "interview_agent",
    "message": "chat_agent",
}


def _route_intent(state: AlgoFlowState) -> str:
    return INTENT_MAP.get(state.get("intent", "message"), "chat_agent")


async def _problem_node(state: AlgoFlowState) -> AlgoFlowState:
    from app.ai.agents.problem_agent import understand_problem
    result = await understand_problem(
        problem=state.get("problem", {}),
        level=state.get("level", "beginner"),
    )
    return {
        "agent": "problem_agent",
        "content": _format_problem_understanding(result),
        "metadata": result,
    }


async def _hint_node(state: AlgoFlowState) -> AlgoFlowState:
    from app.ai.agents.hint_agent import generate_hint
    from app.core.redis import get_redis

    redis_client = None
    try:
        redis_client = await get_redis()
    except Exception:
        pass

    hint = await generate_hint(
        problem=state.get("problem", {}),
        level=state.get("hint_level", 1),
        current_code=state.get("code"),
        previous_hints=state.get("previous_hints", []),
        redis=redis_client,
        session_id=state.get("session_id", ""),
    )
    return {
        "agent": "hint_agent",
        "content": hint,
        "metadata": {"level": state.get("hint_level", 1), "agent": "hint_agent"},
    }


async def _code_review_node(state: AlgoFlowState) -> AlgoFlowState:
    from app.ai.agents.code_review_agent import review_code
    result = await review_code(
        code=state.get("code", ""),
        language=state.get("language", "python"),
        problem=state.get("problem", {}),
        execution_result=state.get("execution_result"),
    )
    return {
        "agent": "code_review_agent",
        "content": _format_code_review(result),
        "metadata": {**result, "agent": "code_review_agent"},
    }


async def _chat_node(state: AlgoFlowState) -> AlgoFlowState:
    llm = get_llm_client()
    message = state.get("message", "")
    problem = state.get("problem", {})
    if not llm.is_configured():
        title = problem.get("title") or "this problem"
        return {
            "agent": "chat_agent",
            "content": (
                f"AI Tutor is running in offline mode (no LLM API key configured in `.env`). "
                f"For **{title}**, try using the **Hints** tab to unlock curated progressive hints, "
                f"or add `GEMINI_API_KEY` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` to `.env` to enable live AI tutoring."
            ),
            "metadata": {"agent": "chat_agent", "offline": True},
        }

    system = (
        "You are AlgoFlow, an expert DSA tutor. Help students learn algorithms and data structures "
        "without immediately spoiling full solutions unless explicitly asked."
    )
    context_parts = []
    if problem.get("title"):
        context_parts.append(f"Current problem: {problem['title']}")
    if state.get("code"):
        context_parts.append(f"Student's {state.get('language', 'code')}:\n```{state.get('language', '')}\n{state['code'][:1200]}\n```")
    context_parts.append(f"Student asks: {message}")
    response = await llm.generate("\n\n".join(context_parts), system=system)
    return {"agent": "chat_agent", "content": response, "metadata": {"agent": "chat_agent"}}


def _build_graph():
    from langgraph.graph import StateGraph, END

    graph = StateGraph(AlgoFlowState)
    graph.add_node("problem_agent", _problem_node)
    graph.add_node("hint_agent", _hint_node)
    graph.add_node("code_review_agent", _code_review_node)
    graph.add_node("chat_agent", _chat_node)

    graph.set_conditional_entry_point(
        _route_intent,
        {
            "problem_agent": "problem_agent",
            "hint_agent": "hint_agent",
            "code_review_agent": "code_review_agent",
            "interview_agent": "chat_agent",
            "chat_agent": "chat_agent",
        },
    )
    graph.add_edge("problem_agent", END)
    graph.add_edge("hint_agent", END)
    graph.add_edge("code_review_agent", END)
    graph.add_edge("chat_agent", END)
    return graph.compile()


_compiled_graph = None


def get_orchestrator_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = _build_graph()
    return _compiled_graph


async def run_ai_orchestrator(
    user_id: str,
    session_id: str,
    intent: str,
    payload: dict,
) -> AsyncGenerator[dict, None]:
    """
    Route the request to the appropriate agent via LangGraph and stream chunks.
    Yields dicts: { "type": "chunk"|"done"|"error", "content": str, "metadata": dict }
    """
    agent = INTENT_MAP.get(intent, "chat_agent")
    llm = get_llm_client()

    try:
        # For live chat when LLM is configured, stream token-by-token
        if agent == "chat_agent" and llm.is_configured():
            system = (
                "You are AlgoFlow, an expert DSA tutor. Help students learn algorithms and data structures "
                "without immediately spoiling full solutions unless explicitly asked."
            )
            problem = payload.get("problem", {})
            parts = []
            if problem.get("title"):
                parts.append(f"Current problem: {problem['title']}")
            if payload.get("code"):
                lang = payload.get("language", "")
                parts.append(f"Student's code:\n```{lang}\n{payload['code'][:1200]}\n```")
            parts.append(payload.get("message", ""))

            async for chunk in llm.stream("\n\n".join(parts), system=system):
                yield {"type": "chunk", "content": chunk, "metadata": {}}
            yield {"type": "done", "content": "", "metadata": {"agent": "chat_agent"}}
            return

        state: AlgoFlowState = {
            "user_id": user_id,
            "session_id": session_id,
            "intent": intent,
            "problem": payload.get("problem", {}),
            "code": payload.get("code", "") or "",
            "language": payload.get("language", "python"),
            "hint_level": payload.get("hint_level", 1),
            "previous_hints": payload.get("previous_hints", []),
            "level": payload.get("level", "beginner"),
            "message": payload.get("message", ""),
            "execution_result": payload.get("execution_result"),
        }

        graph = get_orchestrator_graph()
        result = await graph.ainvoke(state)
        yield {
            "type": "chunk",
            "content": result.get("content", ""),
            "metadata": result.get("metadata", {}),
        }
        yield {
            "type": "done",
            "content": "",
            "metadata": {"agent": result.get("agent", agent)},
        }

    except Exception as e:
        yield {"type": "error", "content": str(e), "metadata": {}}


def _format_problem_understanding(data: dict) -> str:
    """Format structured problem understanding into readable markdown."""
    lines = [
        f"## {data.get('objective', '')}",
        "",
        "### Key Observations",
        *[f"- {obs}" for obs in data.get("key_observations", [])],
        "",
        "### Edge Cases to Consider",
        *[f"- {ec}" for ec in data.get("edge_cases", [])],
        "",
        "### Expected Complexity",
        f"- Time: `{data.get('expected_time_complexity', '?')}`",
        f"- Space: `{data.get('expected_space_complexity', '?')}`",
        "",
        "### Concepts Involved",
        ", ".join(f"`{c}`" for c in data.get("dsa_concepts", [])),
        "",
        "---",
        f"**Think about this:** {data.get('guiding_question', '')}",
    ]
    return "\n".join(lines)


def _format_code_review(data: dict) -> str:
    """Format code review into readable markdown."""
    bugs = data.get("bugs", [])
    lines = [
        f"### Overall: {data.get('overall_assessment', '')}",
        "",
        f"**Complexity:** Time `{data.get('complexity', {}).get('time', '?')}` | Space `{data.get('complexity', {}).get('space', '?')}`",
        "",
    ]
    if bugs:
        lines += [
            "### Issues Found",
            *[f"- Line {b.get('line', '?')}: {b.get('description', '')} — _{b.get('hint', '')}_" for b in bugs],
            "",
        ]
    edge_cases = data.get("edge_cases_missed", [])
    if edge_cases:
        lines += ["### Edge Cases Missed", *[f"- {ec}" for ec in edge_cases], ""]
    hint = data.get("debugging_hint")
    if hint:
        lines += ["### Debug Hint", hint]
    return "\n".join(lines)
