"""Code Review Agent — analyzes code for bugs, complexity, and improvements."""

from __future__ import annotations
import json
import re
from app.ai.llm import get_llm_client

SYSTEM_PROMPT = """You are AlgoFlow's Code Review Agent — a senior software engineer and DSA expert.
Analyze code thoroughly but educationally. Help students learn, not just fix code.
Be specific, cite line numbers when possible, and explain *why* something is wrong."""


async def review_code(
    code: str,
    language: str,
    problem: dict,
    execution_result: dict | None = None,
) -> dict:
    """Perform comprehensive code review."""
    llm = get_llm_client()

    if llm.is_configured():
        exec_context = ""
        if execution_result:
            exec_context = f"""
Execution Result:
- Status: {execution_result.get('status')}
- Output: {str(execution_result.get('stdout', ''))[:300]}
- Error: {str(execution_result.get('stderr', ''))[:300]}
- Time: {execution_result.get('exec_time_ms')}ms
"""

        prompt = f"""Review this {language} solution for the problem: "{problem.get('title', 'DSA Problem')}"

Problem constraints: {problem.get('constraints', 'N/A')}
Expected complexity: Time {problem.get('expected_time_complexity', '?')}, Space {problem.get('expected_space_complexity', '?')}
{exec_context}

Code:
```{language}
{code}
```

Provide a thorough review as JSON:
{{
  "overall_assessment": "brief summary",
  "correctness": {{
    "is_correct": true,
    "issues": []
  }},
  "complexity": {{
    "time": "O(?)",
    "space": "O(?)",
    "time_explanation": "why this time complexity",
    "space_explanation": "why this space complexity",
    "is_optimal": true,
    "optimization_hint": "hint if not optimal"
  }},
  "bugs": [
    {{"line": 5, "description": "what's wrong", "hint": "how to fix direction"}}
  ],
  "edge_cases_missed": [],
  "code_quality": {{
    "readability": 8,
    "variable_naming": "good",
    "suggestions": []
  }},
  "debugging_hint": "If code fails, check this first..."
}}

Return ONLY valid JSON."""

        try:
            response = await llm.generate(prompt, system=SYSTEM_PROMPT)
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
        except Exception:
            pass

    # Heuristic offline fallback review
    lines = code.splitlines()
    loop_count = len(re.findall(r"\b(for|while)\b", code))
    nested_loops = loop_count >= 2
    est_time = "O(n^2)" if nested_loops else ("O(n)" if loop_count >= 1 else "O(1)")
    return {
        "overall_assessment": "Offline heuristic review (configure an LLM API key in .env for deep AI code review).",
        "correctness": {"is_correct": False, "issues": ["Submit against test cases to verify correctness."]},
        "complexity": {
            "time": est_time,
            "space": "O(n)" if any(k in code for k in ["dict", "map", "set", "vector", "list", "[]"]) else "O(1)",
            "time_explanation": f"Detected {loop_count} loop construct(s) in {len(lines)} lines.",
            "space_explanation": "Estimated from data structure usage.",
            "is_optimal": est_time == problem.get("expected_time_complexity"),
            "optimization_hint": f"Target complexity is {problem.get('expected_time_complexity', 'optimal')}." if problem.get("expected_time_complexity") else "",
        },
        "bugs": [],
        "edge_cases_missed": ["Empty or single-element input", "Duplicate values", "Negative numbers / boundary constraints"],
        "code_quality": {
            "readability": 7,
            "variable_naming": "ok",
            "suggestions": ["Add an LLM API key in .env to unlock line-by-line AI feedback."],
        },
        "debugging_hint": "Trace your solution with the smallest possible input and boundary values.",
    }


async def analyze_complexity(code: str, language: str) -> dict:
    """Analyze just the time and space complexity of code."""
    llm = get_llm_client()

    if llm.is_configured():
        prompt = f"""Analyze the time and space complexity of this {language} code:

```{language}
{code}
```

Return JSON:
{{
  "time_complexity": "O(?)",
  "space_complexity": "O(?)",
  "time_explanation": "step-by-step analysis",
  "space_explanation": "what uses space",
  "loops_analysis": "how loops contribute",
  "can_be_optimized": false,
  "optimization_suggestion": "if yes, what approach"
}}

Return ONLY valid JSON."""

        try:
            response = await llm.generate(prompt)
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
        except Exception:
            pass

    loop_count = len(re.findall(r"\b(for|while)\b", code))
    has_sort = bool(re.search(r"\bsort(ed)?\s*\(", code))
    if loop_count >= 2:
        time_c = "O(n^2)"
    elif has_sort:
        time_c = "O(n log n)"
    elif loop_count == 1:
        time_c = "O(n)"
    else:
        time_c = "O(1)"

    return {
        "time_complexity": time_c,
        "space_complexity": "O(n)" if any(k in code for k in ["dict", "unordered_map", "map", "set", "vector"]) else "O(1)",
        "time_explanation": f"Heuristic estimate based on {loop_count} loop(s){' and sorting' if has_sort else ''}. Configure an LLM key for exact analysis.",
        "space_explanation": "Estimated from auxiliary collections detected in source code.",
        "loops_analysis": f"Found {loop_count} loop keyword(s).",
        "can_be_optimized": loop_count >= 2,
        "optimization_suggestion": "Consider hashing, two pointers, or sorting if nested loops scan the same input." if loop_count >= 2 else "",
    }
