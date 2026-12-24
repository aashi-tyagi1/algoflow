import redis.asyncio as aioredis
from app.core.config import settings

_redis_client: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def close_redis():
    global _redis_client
    if _redis_client:
        await _redis_client.aclose()
        _redis_client = None


# ── Key builders ──────────────────────────────────────────────────

def session_key(user_id: str) -> str:
    return f"session:{user_id}"


def ai_context_key(session_id: str) -> str:
    return f"ai_context:{session_id}"


def problem_cache_key(problem_id: str) -> str:
    return f"problem_cache:{problem_id}"


def rate_limit_key(user_id: str, endpoint: str) -> str:
    return f"rate_limit:{user_id}:{endpoint}"


def exec_state_key(run_id: str) -> str:
    return f"exec_state:{run_id}"


def hint_session_key(attempt_id: str) -> str:
    return f"hint_session:{attempt_id}"
