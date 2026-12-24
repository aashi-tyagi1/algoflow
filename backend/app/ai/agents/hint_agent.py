"""
Hint Agent — Progressive 5-level hint generation.
Maintains conversational context and falls back to curated problem hints_meta
when no LLM API key is configured.
"""

from __future__ import annotations
import json
import redis.asyncio as aioredis
from app.ai.llm import get_llm_client
from app.core.redis import hint_session_key

SYSTEM_PROMPT = """You are AlgoFlow's Hint Agent — a DSA coach, not an answer machine.

Your job is to provide hints at exactly the requested level:

Level 1 — Conceptual: Give direction only. No algorithms, no data structures.
Level 2 — Strategy: Introduce the technique category without specifics.
Level 3 — Pseudocode: Give structured pseudocode — no actual code.
Level 4 — Code Skeleton: Show the structure with blanks or TODOs.
Level 5 — Full Explanation: Complete solution with detailed explanation of every decision.

CRITICAL RULES:
- NEVER skip levels. If asked for level 2, give exactly level 2.
- Each hint must be meaningfully more revealing than the previous.
- Do not repeat information from previous hints verbatim.
- Keep hints concise — 2-4 sentences for levels 1-2, 5-8 for levels 3-5.
"""

LEVEL_PROMPTS = {
    1: "Give a CONCEPTUAL direction only. No algorithms mentioned. Pure thinking direction.",
    2: "Give a STRATEGIC hint. Introduce the technique category. Do not name the exact algorithm.",
    3: "Give PSEUDOCODE. No runnable code. Just structured logic.",
    4: "Give a CODE SKELETON with the function signature, loop structure, and key operations as comments/TODOs.",
    5: "Give the COMPLETE SOLUTION with detailed line-by-line explanation. Include time/space complexity analysis.",
}


async def generate_hint(
    problem: dict,
    level: int,
    current_code: str | None,
    previous_hints: list[dict],
    redis: aioredis.Redis | None,
    session_id: str,
) -> str:
    """Generate a hint at the given level, using curated hints_meta if LLM is unconfigured."""
    hints_meta = problem.get("hints_meta") or {}
    meta_key = f"level_{level}"
    fallback_hint = hints_meta.get(meta_key)

    llm = get_llm_client()
    if llm.is_configured():
        previous_context = ""
        if previous_hints:
            previous_context = "\n\nPrevious hints already given:\n" + "\n".join(
                f"Level {h['level']}: {h['text']}" for h in previous_hints
            )

        code_context = ""
        if current_code and current_code.strip():
            code_context = f"\n\nStudent's current attempt:\n```\n{current_code[:1000]}\n```"

        prompt = f"""Problem: {problem.get('title', 'DSA Problem')}

Statement: {problem.get('statement', '')[:500]}

Hints metadata: {json.dumps(hints_meta)}
{previous_context}
{code_context}

Task: {LEVEL_PROMPTS.get(level, LEVEL_PROMPTS[5])}

Generate a Level {level} hint now. Be educational, not prescriptive.
Respond with just the hint text — no JSON, no labels."""

        try:
            hint = (await llm.generate(prompt, system=SYSTEM_PROMPT, temperature=0.6)).strip()
            await _cache_hint(redis, session_id, level, hint)
            return hint
        except Exception:
            pass

    if fallback_hint:
        await _cache_hint(redis, session_id, level, fallback_hint)
        return fallback_hint

    generic_fallbacks = {
        1: "Break the problem down into a tiny example and trace what information you need to remember as you process each element.",
        2: "Think about which data structure makes repeated lookups or ordering operations cheaper than a nested loop.",
        3: "Write down the step-by-step pseudocode for a brute-force solution first, then look for redundant work you can eliminate.",
        4: "Start with the input parsing and main loop structure, leaving clear comments for the state updates and edge-case checks.",
        5: "Configure an LLM API key in `.env` for custom Level 5 walkthroughs tailored to your code.",
    }
    return generic_fallbacks.get(level, generic_fallbacks[5])


async def _cache_hint(redis: aioredis.Redis | None, session_id: str, level: int, hint: str) -> None:
    if not redis or not session_id:
        return
    try:
        await redis.hset(hint_session_key(session_id), f"level_{level}", hint)
        await redis.expire(hint_session_key(session_id), 86400)
    except Exception:
        pass
