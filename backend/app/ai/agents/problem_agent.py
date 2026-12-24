"""Problem Understanding Agent — extracts, explains, and structures problem metadata."""

from __future__ import annotations
import json
import re
from app.ai.llm import get_llm_client

SYSTEM_PROMPT = """You are AlgoFlow's Problem Understanding Agent.
Your role is to help students learn DSA by deeply understanding problems — NOT by giving away solutions.

When analyzing a problem:
1. Extract and clearly explain the objective
2. Identify input/output formats with examples
3. List key constraints and what they imply
4. Surface important observations (without revealing the algorithm)
5. List potential edge cases
6. State the expected time/space complexity
7. Identify relevant DSA concepts (without revealing the approach)

DO NOT suggest any algorithm or data structure directly.
Instead, ask a guiding question that nudges the student toward the right direction.
"""


async def understand_problem(problem: dict, level: str = "beginner") -> dict:
    """
    Analyze a problem and return structured understanding at the given level.
    level: "beginner" | "intermediate" | "advanced"
    """
    llm = get_llm_client()

    level_instructions = {
        "beginner": "Use simple language. Avoid jargon. Focus on understanding inputs/outputs.",
        "intermediate": "Use standard CS terminology. Mention complexity expectations.",
        "advanced": "Discuss subtle constraints and potential pitfalls. Mention related problems.",
    }

    if llm.is_configured():
        prompt = f"""Analyze this DSA problem for a {level} student.

Problem Title: {problem.get('title', 'DSA Problem')}
Difficulty: {problem.get('difficulty', 'unknown')}

Problem Statement:
{problem.get('statement', '')}

Constraints:
{problem.get('constraints', 'Not specified')}

Level instruction: {level_instructions.get(level, '')}

Respond with a JSON object:
{{
  "objective": "one clear sentence describing what the problem asks",
  "input_format": "description of inputs",
  "output_format": "description of expected output",
  "key_observations": ["observation 1", "observation 2"],
  "edge_cases": ["edge case 1", "edge case 2"],
  "expected_time_complexity": "O(?)",
  "expected_space_complexity": "O(?)",
  "dsa_concepts": ["concept 1", "concept 2"],
  "guiding_question": "a Socratic question to nudge thinking without revealing the algorithm",
  "explanation": "a natural language explanation appropriate for the level"
}}

Return ONLY valid JSON."""

        try:
            response = await llm.generate(prompt, system=SYSTEM_PROMPT)
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
        except Exception:
            pass

    return {
        "objective": problem.get("title", "Understand the problem statement carefully."),
        "input_format": "See the examples and constraints in the Problem tab.",
        "output_format": "Match the exact output format shown in the examples.",
        "key_observations": [
            "Read the constraints carefully — input size hints at the required time complexity.",
            "Walk through each example by hand before writing code.",
        ],
        "edge_cases": [
            "Minimum input size / empty input",
            "Duplicate or all-equal values",
            "Extreme negative or large integer values",
        ],
        "expected_time_complexity": problem.get("expected_time_complexity") or "Unknown",
        "expected_space_complexity": problem.get("expected_space_complexity") or "Unknown",
        "dsa_concepts": problem.get("topic_tags") or [],
        "guiding_question": "What information do you need to track while scanning the input once?",
        "explanation": problem.get("statement", "")[:600],
    }


async def generate_edge_cases(problem: dict, code: str, language: str) -> list[dict]:
    """Generate targeted edge cases for the given problem and code."""
    llm = get_llm_client()

    if llm.is_configured():
        prompt = f"""You are an edge case generator for DSA problems.

Problem: {problem.get('title', 'DSA Problem')}
Statement: {problem.get('statement', '')}
Constraints: {problem.get('constraints', '')}

Student's code:
```{language}
{code}
```

Generate 6 targeted edge cases that could trip up this specific implementation.
Return JSON:
{{
  "edge_cases": [
    {{"label": "Empty input", "input": "...", "expected_output": "...", "why": "explanation"}}
  ]
}}"""

        try:
            response = await llm.generate(prompt)
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                data = json.loads(match.group())
                return data.get("edge_cases", [])
        except Exception:
            pass

    return [
        {"label": "Minimum size input", "input": "See problem lower-bound constraints", "expected_output": "Verify base case", "why": "Loops and indexing often fail on length 0 or 1."},
        {"label": "Duplicate elements", "input": "Array/string with repeated values", "expected_output": "Handle ties properly", "why": "Hash maps and sorting logic may overwrite or skip duplicates."},
        {"label": "All negative / boundary values", "input": "Values at min/max constraint bounds", "expected_output": "Avoid wrong sentinel init", "why": "Initializing max=0 fails when all values are negative."},
        {"label": "Already sorted / reverse sorted", "input": "Monotonic input sequence", "expected_output": "Optimal runtime & valid output", "why": "Tests pointer termination and worst-case branches."},
    ]
