# AlgoFlow Architecture

## High-Level System

```text
Next.js 14 (App Router + TS + Monaco)
            │
            ▼  REST (/api/v1/*) & WebSocket (/ws/*)
FastAPI Backend (async SQLAlchemy + slowapi + structlog)
  ├── PostgreSQL (primary relational store)
  ├── Redis (session/hint/execution trace cache; optional in dev)
  ├── Execution Engine (subprocess sandbox for Python, C++17, Java)
  │     └── Trace Engine (LLM trace + isolated Python sys.settrace fallback)
  └── LangGraph Orchestrator (StateGraph intent router)
        ├── Problem Understanding Agent
        ├── Progressive Hint Agent (5 levels + hints_meta fallback)
        ├── Code Review & Complexity Agent
        ├── Mock Interview Agent (conduct + evaluate)
        └── Analytics & Recommendation Agent
```

## Data Model (14 Tables)

- **Identity:** `users`
- **Problem Bank:** `problems`, `test_cases` (FK → `problems.id` with `ON DELETE CASCADE`)
- **Practice & Judging:** `attempts`, `submissions`, `execution_runs`, `execution_steps`
- **Hints:** `hint_sessions`, `hint_interactions`
- **Interviews:** `interviews`, `interview_questions`, `interview_feedback`
- **Analytics:** `user_skill_profiles` (unique on `user_id, topic`), `recommendations`

## Key Design Decisions

1. **Graceful Offline Fallbacks:** Every AI agent and Redis cache checks configuration/availability so the entire platform remains testable without external API keys or Redis running locally.
2. **Single-Compile Judging:** `run_submission` compiles C++/Java once per submission before running all test cases, reporting `accepted`, `wrong_answer`, `compilation_error`, `runtime_error`, or `time_limit_exceeded`.
3. **Accurate Progress Tracking:** `record_submission_progress` checks prior accepted submissions before incrementing `users.problems_solved`, updates daily streaks, and recalculates per-topic `user_skill_profiles`.
4. **Cross-Dialect JSON Filtering:** Topic tag queries work identically on PostgreSQL `JSON` and SQLite `JSON` (used by the pytest suite).
5. **Security Note for Production:** The `subprocess` executor enforces timeouts and output limits for local/dev use. For untrusted public traffic, implement and switch `EXECUTOR_BACKEND` to `docker` or `judge0` for kernel-level isolation.
