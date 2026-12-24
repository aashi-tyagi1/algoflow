"""
AlgoFlow FastAPI Application
Production-grade AI-powered DSA learning platform
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import text
import structlog

from app.core.config import settings
from app.core.database import engine
from app.core.redis import get_redis, close_redis
from app.routers import auth, problems, submissions, hints, execution, interviews, analytics, ai, websocket

logger = structlog.get_logger()
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("AlgoFlow starting up", environment=settings.ENVIRONMENT, llm_configured=settings.has_llm_key)
    try:
        redis_client = await get_redis()
        await redis_client.ping()
    except Exception as exc:
        logger.warning("Redis unavailable at startup; continuing in degraded mode", error=str(exc))
    yield
    await close_redis()
    logger.info("AlgoFlow shut down")


app = FastAPI(
    title="AlgoFlow API",
    description="AI-Orchestrated DSA Learning, Code Analysis & Interview Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Middleware ─────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# ── Routers ────────────────────────────────────────────────────────────────────

app.include_router(auth.router, prefix="/api/v1")
app.include_router(problems.router, prefix="/api/v1")
app.include_router(submissions.router, prefix="/api/v1")
app.include_router(hints.router, prefix="/api/v1")
app.include_router(execution.router, prefix="/api/v1")
app.include_router(interviews.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")
app.include_router(websocket.router)

# ── Health Check ───────────────────────────────────────────────────────────────

@app.get("/health", tags=["health"])
async def health():
    db_ok = False
    redis_ok = False
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        pass
    try:
        r = await get_redis()
        await r.ping()
        redis_ok = True
    except Exception:
        pass
    return {
        "status": "healthy" if db_ok else "degraded",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "database": "up" if db_ok else "down",
        "redis": "up" if redis_ok else "down",
        "llm_configured": settings.has_llm_key,
    }


@app.get("/", tags=["root"])
async def root():
    return {
        "name": "AlgoFlow API",
        "version": "1.0.0",
        "docs": "/docs",
        "description": "AI-Orchestrated DSA Learning Platform",
    }
