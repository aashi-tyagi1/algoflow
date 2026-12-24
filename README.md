# AlgoFlow

AI-powered DSA learning, code execution, visualization, and mock technical interview platform built with **FastAPI**, **Next.js (App Router + TypeScript)**, **LangGraph**, **PostgreSQL**, and **Redis**.

## Features

- **Problem Bank** — 24 curated DSA problems (easy/medium/hard) with search, difficulty/topic filters, starter code, and hidden edge-case test suites.
- **Coding Workspace** — Split-pane Monaco editor (Python, C++17, Java), custom stdin runner, and judge submissions against all test cases (single-compile optimization for compiled languages).
- **Execution Trace Visualizer** — Step-by-step playback of algorithm state, array indices, and variables. Uses AI trace generation when an LLM key is configured, and falls back to isolated subprocess Python `sys.settrace` instrumentation offline.
- **Progressive 5-Level Hint Coach** — Escalates cleanly from Conceptual (L1) → Strategy (L2) → Pseudocode (L3) → Code Skeleton (L4) → Full Walkthrough (L5), tracked per attempt with curated offline fallbacks.
- **LangGraph AI Tutor** — Routed via a LangGraph `StateGraph` for problem explanations, code reviews, Big-O complexity analysis, edge-case generation, and Q&A chat (supports Gemini, OpenAI, and Anthropic, plus graceful offline fallbacks).
- **Mock Technical Interviews** — Interactive interview room with scratchpad code editor, turn-by-turn interviewer follow-ups, and 5-dimension evaluation scorecards.
- **Analytics Dashboard** — Solved count (deduplicated per problem), daily streak tracking, topic mastery bars, submission history, performance insights, and dismissible AI recommendations.

## Project Structure

```text
algoflow/
├── backend/
│   ├── app/
│   │   ├── ai/                 # LLM wrapper, LangGraph orchestrator, 5 agents
│   │   ├── core/               # Config, DB, Redis, JWT/bcrypt security, deps
│   │   ├── execution/          # Subprocess executor & execution trace engine
│   │   ├── migrations/         # Alembic async env + initial schema migration
│   │   ├── models/             # 14 SQLAlchemy ORM models
│   │   ├── routers/            # Auth, problems, submissions, hints, execution, interviews, analytics, AI, WS
│   │   ├── schemas/            # Pydantic v2 request/response models
│   │   ├── scripts/seed_db.py  # Seeds 24 problems + demo user
│   │   ├── services/           # Execution & progress tracking service
│   │   ├── tests/              # Pytest async integration suite (SQLite in-memory)
│   │   └── main.py             # FastAPI entrypoint, CORS, rate limiter, health check
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                # Landing, login, register, problems, workspace, interviews, dashboard
│   │   ├── components/         # Navbar, Markdown renderer, TraceVisualizer
│   │   ├── contexts/           # AuthContext
│   │   ├── lib/api.ts          # Typed REST API client
│   │   └── types/              # Shared TypeScript interfaces
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── architecture.md
│   └── api.md
├── docker-compose.yml
├── .env.example
└── Makefile
```

## Quick Start

### Option A: Docker Compose (Recommended)

```bash
cp .env.example .env
# Add your GEMINI_API_KEY (or OPENAI_API_KEY / ANTHROPIC_API_KEY) to .env (optional)
docker compose up --build
```

In a separate terminal, run migrations & seed:

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.scripts.seed_db
```

### Option B: Local Development (without Docker)

1. **Start PostgreSQL & Redis** (or set `DATABASE_URL=sqlite+aiosqlite:///./algoflow.db` in `.env` for quick local testing without Postgres/Redis).
2. **Backend:**
   ```bash
   cp .env.example backend/.env
   cd backend
   python3.11 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   alembic upgrade head
   python -m app.scripts.seed_db
   uvicorn app.main:app --reload --port 8000
   ```
3. **Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

Open:
- Frontend: http://localhost:3000
- Backend API Docs: http://localhost:8000/docs
- Seeded demo account: `demo@algoflow.dev` / `demo1234`

## Running Tests

```bash
cd backend
pytest -v
```

Frontend typecheck & build:

```bash
cd frontend
npm run typecheck && npm run build
```

## Documentation

- [Architecture Overview](docs/architecture.md)
- [API & WebSocket Reference](docs/api.md)
