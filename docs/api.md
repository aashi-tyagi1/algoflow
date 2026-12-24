# AlgoFlow API Reference

Base URL: `http://localhost:8000` (interactive OpenAPI docs at `/docs`).

All protected routes require `Authorization: Bearer <access_token>`.

## Health

- `GET /` — API metadata
- `GET /health` — database, Redis, and LLM configuration status

## Auth (`/api/v1/auth`)

- `POST /register` — create account & return JWT token
- `POST /login` — authenticate & return JWT token
- `GET /me` — current user profile *(auth)*
- `PATCH /me` — update `full_name` *(auth)*

## Problems (`/api/v1/problems`)

- `GET /` — list problems (`?difficulty=&topic=&search=&limit=&offset=`)
- `GET /topics/all` — list all distinct topic tags
- `GET /{slug}` — get full problem details
- `GET /{slug}/test-cases` — list non-hidden sample test cases *(auth)*

## Execution & Submissions (`/api/v1/execution`, `/api/v1/submissions`)

- `POST /execution/run` — execute code with custom stdin and optional `generate_trace: true` *(auth)*
- `GET /execution/trace/{run_id}` — retrieve cached or persisted trace *(auth)*
- `POST /submissions/attempts?problem_id=...` — start an attempt *(auth)*
- `PATCH /submissions/attempts/{attempt_id}/complete` — mark attempt complete *(auth)*
- `POST /submissions` — judge code against all public & hidden test cases *(auth)*
- `GET /submissions` — list user submissions (`?problem_id=&limit=`) *(auth)*
- `GET /submissions/{submission_id}` — get single submission *(auth)*

## Hints (`/api/v1/hints`)

- `POST /request` — unlock next progressive hint level (1–5) for an attempt *(auth)*
- `GET /{attempt_id}/history` — list revealed hints for an attempt *(auth)*

## AI (`/api/v1/ai`)

- `GET /status` — LLM provider & mode (`live` or `offline_fallback`)
- `POST /chat` — chat with LangGraph AI tutor *(auth)*
- `POST /explain-problem` — structured problem understanding (`{problem_id, level}`) *(auth)*
- `POST /review-code` — code review & bug/edge-case analysis (`{code, language, problem_id?, execution_result?}`) *(auth)*
- `POST /analyze-complexity` — time/space complexity analysis (`{code, language}`) *(auth)*
- `POST /generate-edge-cases` — targeted edge cases (`{code, language, problem_id?}`) *(auth)*

## Interviews (`/api/v1/interviews`)

- `POST /` — start interview (`{problem_id, language}`) *(auth)*
- `GET /` — list user's interviews *(auth)*
- `GET /{interview_id}` — fetch transcript, starter code, and feedback *(auth)*
- `POST /{interview_id}/message` — send candidate message & optional code (`{message, code?}`) *(auth)*
- `POST /{interview_id}/end` — end interview & generate scorecard (`{final_code?}`) *(auth)*
- `GET /{interview_id}/feedback` — fetch generated evaluation *(auth)*

## Analytics (`/api/v1/analytics`)

- `GET /dashboard` — summary stats, topic breakdown, recent submissions, recommendations *(auth)*
- `GET /topic-breakdown` — percentage success rates per topic *(auth)*
- `GET /insights` — performance pattern summary *(auth)*
- `POST /refresh-recommendations` — generate fresh recommendations *(auth)*
- `POST /recommendations/{rec_id}/dismiss` — dismiss a recommendation *(auth)*
- `GET /submission-history` — chronological submission log (`?days=30`) *(auth)*

## WebSockets

- `WS /ws/ai?token=<jwt>` — streaming AI chat/hint/review via LangGraph
- `WS /ws/execution/{run_id}?token=<jwt>` — fetch/stream execution status
