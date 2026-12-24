"""Interview Agent — conducts mock technical interviews and evaluates candidates."""

from __future__ import annotations
import json
import re
from app.ai.llm import get_llm_client

INTERVIEWER_SYSTEM = """You are a senior software engineer at a top tech company conducting a technical DSA interview.

Your behavior:
- Be professional but approachable
- Ask one question at a time
- React naturally to the candidate's answers
- Do NOT give away solutions
- Do ask follow-up questions about complexity, edge cases, and alternative approaches
- If the candidate is stuck, give minimal hints only if they've been stuck for a while
- Evaluate code when presented
- Be concise — interviewers don't give long speeches

Stay in character. You are the interviewer. The candidate is messaging you.
"""

EVALUATOR_SYSTEM = """You are an objective technical interview evaluator.
Analyze the full interview transcript and give a fair, detailed evaluation.
Base scores on actual demonstrated knowledge, not on impressions."""


async def conduct_interview(
    interview_id: str,
    problem: dict,
    transcript: list[dict],
    message: str,
    code: str | None,
) -> str:
    """Generate the next interviewer message."""
    llm = get_llm_client()

    if llm.is_configured():
        try:
            if message == "__START__":
                prompt = f"""Start a mock technical interview for this problem:

Title: {problem.get('title', 'DSA Problem')}
Difficulty: {problem.get('difficulty', 'Medium')}
Statement: {problem.get('statement', '')[:400]}

Greet the candidate, give a brief intro, present the problem clearly.
Do NOT solve it. Just present it and ask what their initial thoughts are.
Keep it under 150 words."""
                return await llm.generate(prompt, system=INTERVIEWER_SYSTEM, temperature=0.8)

            transcript_text = "\n".join([
                f"{t['role'].upper()}: {t.get('content', '')}"
                + (f"\n[Code submitted]:\n```\n{t.get('code', '')[:500]}\n```" if t.get("code") else "")
                for t in transcript[-10:]
            ])

            code_context = f"\n\nCandidate's latest code:\n```\n{code[:800]}\n```" if code else ""

            prompt = f"""Problem: {problem.get('title', 'DSA Problem')}
Statement: {problem.get('statement', '')[:300]}

Recent transcript:
{transcript_text}
{code_context}

The candidate just said: "{message}"

Respond as the interviewer. Be natural, professional, concise. Ask the right next question."""

            return await llm.generate(prompt, system=INTERVIEWER_SYSTEM, temperature=0.8)
        except Exception:
            pass

    # Scripted fallback interviewer when LLM is unconfigured
    if message == "__START__":
        return (
            f"Welcome to your AlgoFlow mock interview! Today we'll work on **{problem.get('title', 'this problem')}** "
            f"({problem.get('difficulty', 'medium')}). Before jumping into code, could you summarize the problem "
            f"in your own words and share your initial approach?"
        )

    turn = len([t for t in transcript if t.get("role") == "candidate"])
    prompts = [
        "That's a good start. What data structure would help you optimize the lookup or state transitions here, and why?",
        "What would be the time and space complexity of that approach? Are there any trade-offs to consider?",
        "Go ahead and implement your solution in the code editor, then share it when you're ready.",
        "Walk me through how your code handles edge cases — such as empty inputs, duplicates, or extreme values.",
        "Thanks for walking through your solution! We're ready to wrap up whenever you click **End & Evaluate**.",
    ]
    return prompts[min(max(0, turn - 1), len(prompts) - 1)]


async def evaluate_interview(
    transcript: list[dict],
    problem: dict,
    final_code: str | None,
) -> dict:
    """Generate comprehensive interview evaluation."""
    llm = get_llm_client()

    if llm.is_configured():
        transcript_text = "\n".join([
            f"{t['role'].upper()}: {t.get('content', '')}"
            for t in transcript
        ])
        code_context = f"\n\nFinal Code:\n```\n{final_code[:1500]}\n```" if final_code else ""

        prompt = f"""Evaluate this technical interview for problem: {problem.get('title', 'DSA Problem')} (Difficulty: {problem.get('difficulty', 'Medium')})

Full Transcript:
{transcript_text[:4000]}
{code_context}

Provide a comprehensive evaluation as JSON:
{{
  "overall_score": 75,
  "problem_solving": 80,
  "dsa_knowledge": 72,
  "communication": 85,
  "complexity_analysis": 68,
  "debugging": 71,
  "strengths": "What the candidate did well...",
  "weaknesses": "Areas needing improvement...",
  "recommendation": "Specific next steps to improve...",
  "verdict": "Strong Hire | Hire | No Hire | Strong No Hire",
  "key_moments": [
    {{"moment": "Correctly identified approach", "impact": "positive"}}
  ]
}}

Be fair, specific, and constructive. Return ONLY valid JSON."""

        try:
            response = await llm.generate(prompt, system=EVALUATOR_SYSTEM)
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
        except Exception:
            pass

    # Deterministic fallback score based on participation
    candidate_msgs = [t for t in transcript if t.get("role") == "candidate"]
    base = min(85, 50 + len(candidate_msgs) * 6 + (10 if final_code and final_code.strip() else 0))
    return {
        "overall_score": base,
        "problem_solving": base,
        "dsa_knowledge": max(45, base - 5),
        "communication": min(90, base + 5),
        "complexity_analysis": max(40, base - 8),
        "debugging": max(45, base - 4),
        "strengths": f"Participated in {len(candidate_msgs)} interview turn(s){' and submitted code' if final_code else ''}.",
        "weaknesses": "Offline evaluation mode — configure an LLM API key in .env for deep rubric scoring.",
        "recommendation": "Add your LLM API key to enable personalized follow-ups and detailed hiring rubric feedback.",
        "verdict": "Hire" if base >= 75 else "Practice Recommended",
        "key_moments": [],
    }
