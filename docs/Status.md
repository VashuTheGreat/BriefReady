# BriefReady — Status & Progress

**Last checked:** 29 December 2026  
**Branch / latest commit:** `agent` (`1677447 agent added`, plus uncommitted database, LangSmith, and session-route changes)  
**Submission deadline in the planning documents:** 31 December 2026, 10:00 AM IST (confirm against the official hackathon instructions).  
**Overall status:** FastAPI backend (`/health`, `/api/v1/categories/`, `/api/v1/analyze`, `/api/v1/sessions/*`), LangSmith startup initialization, Neon PostgreSQL with SQLAlchemy 2.0 Async ORM (`analysis` table auto-created on startup), and the parallel LangGraph analysis engine are implemented and verified (`ruff check .`, live NeonDB connectivity, mocked LLM & session CRUD checks). Evidence Gate, deterministic fallback, live Groq/LangSmith end-to-end verification, brief/review/export routes, pytest suite, frontend, evaluation dataset, interviews, and deployment are still pending.

> This tracker describes the repository state checked on the date above. A planned task is not complete until its implementation or result exists and has been verified.

## Snapshot

| Workstream | Current state | Completed | Still needed |
| --- | --- | --- | --- |
| Product scope and planning | Docs present | Scope, user journey, requirements, architecture, and evaluation plan documented | Align client-request storage behavior/consent with Section 7 of `BUILD_SPEC.md` |
| Repository foundation | Implemented | `uv` project (`pyproject.toml`, `uv.lock`), `Makefile`, `.env.example`, Git history on `main`/`agent`, `api/` and `src/` layout, `graph.png` | Populate root `README.md`; commit current working tree changes |
| Observability & tracing | Implemented | Logfire config/instrumentation (`src/core/logger.py`, `src/core/startup.py`), standardized spans across nodes/DB/API routes, LangSmith startup initializer (`src/core/langsmith.py`) | Verify remote LangSmith trace ingestion with live credentials |
| Database (Neon PostgreSQL) | Implemented & live-connected | `psycopg[binary,pool]` + `sqlalchemy[asyncio]` engine/session setup (`src/services/database/postgres.py`), `AnalysisTable` ORM model (`api/schemas/tables/analysis_table.py`), startup `create_all`, shutdown dispose, health check; live NeonDB connect/health verified | Alembic migrations for future schema changes; review permanent storage of `user_message` |
| Backend API | Core + session CRUD implemented | `api/main.py`, `GET /health`, `GET /api/v1/categories/`, `POST /api/v1/analyze` (persists to DB), `GET /api/v1/sessions/`, `GET /api/v1/sessions/{session_id}`, `POST /api/v1/sessions/`, `PATCH /api/v1/sessions/{session_id}` | Requirement-level review, question generation, brief compose/export, evaluation routes, rate limiting, live end-to-end API smoke test |
| AI analysis engine | Core graph implemented | Parallel LangGraph (`START -> project_node, question_node, requirement_node -> reducer_node -> END`), `ChatGroq` LLM service, `ChatPromptTemplate` with optional `MessagesPlaceholder`, Pydantic structured output + `ProjectCategory` `Literal`, runtime `schema_without_id` popping + deterministic `A`/`R`/`U`/`Q` short IDs | Evidence Gate (exact substring + character offset verification), conflict detection, deterministic rule-based fallback, live Groq verification |
| Testing & code quality | Lint verified; tests pending | `ruff check .` passes (`All checks passed!`); mocked async parallel graph, schema-stripping, session CRUD, and analysis persistence checks run manually | Persistent `pytest` suite covering API routes, DB session routes, graph nodes, Evidence Gate, and fallback |
| Frontend | Not implemented | None verified | Next.js app, workspace, review, questions, brief, and evaluation views |
| Evaluation | Plan documented only | Metrics and dataset plan defined | Labelled dataset, runner, human review, and actual results |
| User research | Plan documented only | Interview guide/questions are in planning docs | Recruit and interview 5–8 professionals; anonymize notes and report findings |
| Deployment and submission | Not started | None verified | Deploy, test public flow, prepare final materials, and submit |

## Verified completed work

### Planning & documentation
- [x] `docs/README.md`, `docs/PROJECT_OVERVIEW.md`, `docs/BUILD_SPEC.md`, `docs/EVALUATION_AND_RESEARCH.md`, and `docs/Status.md` are present and updated for the current repo state.

### Repository & runtime foundation
- [x] `pyproject.toml`, `uv.lock`, `.env.example`, and `Makefile` (`dev` and `start` targets using `uvicorn api.main:app`) are in place, including `psycopg[binary,pool]` (`3.3.11` / `3.3.4`) and `sqlalchemy[asyncio]` (`2.1.10`).
- [x] Settings loaded via Pydantic Settings in `src/config/settings.py`: app metadata, `GROQ_*`, `LOGFIRE_*`, `LANGSMITH_*` (`TRACING`, `API_KEY`, `PROJECT`, `ENDPOINT`), and Postgres settings (`DATABASE_URL`, `DB_POOL_MIN_SIZE`, `DB_POOL_MAX_SIZE`, `DB_CONNECT_TIMEOUT`, `DB_SSLMODE`). `NEON_API_KEY` is intentionally omitted because Neon SQL connections only require `DATABASE_URL`.
- [x] Logfire setup in `src/core/logger.py`; LangSmith initializer in `src/core/langsmith.py` (`configure_langsmith`, `get_langsmith_client`); FastAPI startup/shutdown lifecycle in `src/core/startup.py` wiring Logfire, logger, LangSmith, and Neon PostgreSQL.

### Database (`src/services/database/` & `api/schemas/tables/`)
- [x] `src/services/database/postgres.py` provides SQLAlchemy 2.0 Async `Base`, URL normalization (`postgresql://` / `postgres://` → `postgresql+psycopg://`), `init_database()` (runs `SELECT 1` and `Base.metadata.create_all`; skips gracefully when `DATABASE_URL` is empty), `close_database()`, `get_db_session()` FastAPI dependency (rolls back on error; HTTP `503` if uninitialized), `get_db_engine()`, `get_session_factory()`, and `check_database_health()`.
- [x] `api/schemas/tables/analysis_table.py` defines `AnalysisTable(Base)` (`__tablename__ = "analysis"`) with UUID `id` (`String(64)` PK), `session_name`, nullable `JSONB` columns (`user_message`, `project_summary`, `requirements`, `clarification_questions`), `created_at`, and `updated_at`.

### FastAPI backend (`api/`)
- [x] `api/main.py` configured with lifespan hooks, CORS middleware, global exception handler logging to Logfire, and router mounting.
- [x] `GET /health` in `api/routes/health.py` returns service liveness metadata.
- [x] `GET /api/v1/categories/` in `api/routes/categories.py` returns the 8 supported `ProjectCategory` values (`CategoryResponse`).
- [x] Session CRUD routes in `api/routes/auth_routes.py` using `api/schemas/sessions.py`:
  - `GET /api/v1/sessions/` — list all sessions ordered by `updated_at DESC`.
  - `GET /api/v1/sessions/{session_id}` — fetch a single session (`404` if missing).
  - `POST /api/v1/sessions/` — create a session from `session_name` with a generated UUID `id` (`201`).
  - `PATCH /api/v1/sessions/{session_id}` — partial update of session fields (`400` if empty body, `404` if missing).
- [x] `POST /api/v1/analyze` in `api/routes/analysis.py` validates input via `AnalysisRequest` (optional `session_id`), runs the cached parallel LangGraph via `await graph.ainvoke(...)`, persists output to the `analysis` table (updates existing session after `404` check before LLM call, or creates a new UUID row), and returns `AnalysisResponse` (`analysis_id`, `session_id`, `elapsed_ms`, `project_summary`, `requirements`, `clarification_questions`).

### Parallel LangGraph analysis engine (`src/agents/` & `src/services/llm/`)
- [x] `src/services/llm/groq.py` provides cached `get_llm(temperature=0)` returning `ChatGroq(model=settings.groq_model, ...)` with Logfire span `llm.get_llm`.
- [x] `src/agents/models/structure/analyser.py` defines Pydantic structured output models (`ProjectSummary` with 8-value `ProjectCategory` `Literal`, `ConfirmedRequirements`, `UncertainRequirements`, `MissingRequirements`, `Requirements`, `ClarificationQuestions`, `ClarificationQuestionsOutput`, `AgentOutput`), `generate_short_id(prefix, used)`, and `schema_without_id(model_cls)`.
- [x] `src/agents/models/state.py` defines `AgentState` with distinct parallel output fields (`project_summary`, `requirements`, `clarification_questions`, `agent_output`), `project_category`, and `chat_history`.
- [x] `src/agents/prompts/analyser_prompt.py` defines `PROJECT_PROMPT`, `REQUIREMENTS_PROMPT`, and `QUESTION_PROMPT` using `ChatPromptTemplate.from_messages(...)` with optional `MessagesPlaceholder("chat_history", optional=True)`.
- [x] Async non-blocking nodes decorated with LangSmith `@traceable` and wrapped in standardized Logfire spans (`project_node`, `question_node`, `requirement_node`, `reducer_node`); `question_node` and `requirement_node` strip `id` via `schema_without_id(...)` and assign deterministic `Q`/`R`/`U` short IDs after invocation.
- [x] `src/agents/builder.py` defines `create_graph()` compiling the parallel graph and generating `graph.png` at the repo root (gracefully handling `mermaid.ink` rendering failures).

### Verified checks (run on 29 December 2026)
- [x] `ruff check .` passed with `0` errors (`All checks passed!`).
- [x] Verified OpenAPI paths: `['/api/v1/analyze', '/api/v1/categories/', '/api/v1/sessions/', '/api/v1/sessions/{session_id}', '/health']`.
- [x] **Live NeonDB check:** `init_database()` connected directly via `DATABASE_URL` (`CONNECTED: True`), created the `analysis` table automatically, `check_database_health()` returned `HEALTHY: True`, and `close_database()` closed cleanly.
- [x] Verified `configure_langsmith()` disabled/enabled behavior and startup hook integration (`app.state.langsmith_enabled`).
- [x] Verified mocked async session CRUD (`create_session`, `get_all_sessions`, `get_session`, `update_session`), analysis DB persistence (create, update existing `session_id`, `404` on unknown `session_id`), parallel graph execution, `schema_without_id` binding, and `A`/`R`/`U`/`Q` ID generation.
- [x] Verified `graph.png` exists at the repository root.

> **Note:** Graph inference checks above used **mocked LLM responses**. Live Groq inference, remote LangSmith trace ingestion, and Logfire cloud export have not yet been verified end to end.

## Current repository layout

```text
Brid/
├── api/
│   ├── auth/
│   ├── main.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── analysis.py
│   │   ├── auth_routes.py
│   │   ├── categories.py
│   │   └── health.py
│   └── schemas/
│       ├── __init__.py
│       ├── analysis.py
│       ├── categories.py
│       ├── sessions.py
│       └── tables/
│           ├── __init__.py
│           └── analysis_table.py
├── docs/
│   ├── BUILD_SPEC.md
│   ├── EVALUATION_AND_RESEARCH.md
│   ├── PROJECT_OVERVIEW.md
│   ├── README.md
│   └── Status.md
├── evals/
├── src/
│   ├── agents/
│   │   ├── builder.py
│   │   ├── models/
│   │   │   ├── state.py
│   │   │   └── structure/analyser.py
│   │   ├── nodes/
│   │   │   ├── project_node.py
│   │   │   ├── question_node.py
│   │   │   ├── reducer_node.py
│   │   │   └── requirements_node.py
│   │   └── prompts/analyser_prompt.py
│   ├── config/settings.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── langsmith.py
│   │   ├── logger.py
│   │   └── startup.py
│   └── services/
│       ├── database/
│       │   ├── __init__.py
│       │   └── postgres.py
│       └── llm/groq.py
├── tests/
├── .env.example
├── graph.png
├── Makefile
├── pyproject.toml
├── README.md
└── uv.lock
```

## Remaining work

### 1. Repository and foundation
- [ ] Populate the root `README.md` with setup, environment variables, and run instructions.
- [ ] Commit current working tree changes on branch `agent`.
- [ ] Verify live Groq inference, LangSmith remote trace ingestion, and Logfire cloud export using real environment variables.
- [ ] Decide retention / consent policy for `analysis.user_message` (currently persisted by `POST /api/v1/analyze` — align with Section 7 privacy commitments in `BUILD_SPEC.md`).

### 2. Backend and core analysis reliability
- [ ] Implement the **Evidence Gate**: exact substring validation, character offset (`start_offset`/`end_offset`) verification, and downgrading/rejecting unsupported confirmed requirements.
- [ ] Add contradiction / conflict detection.
- [ ] Implement deterministic rule-based fallback for unavailable or invalid LLM output.
- [ ] Add remaining MVP routes (`PATCH /api/v1/requirements/{id}`, `/api/v1/questions/generate`, `/api/v1/brief/generate`, `/api/v1/brief/export`, and protected evaluation endpoints as needed).
- [ ] Add Alembic migrations when evolving the `analysis` schema beyond `create_all`.
- [ ] Add rate limiting on analysis endpoints.
- [ ] Write and run a `pytest` suite in `tests/` (currently only `__init__.py` exists).

### 3. Frontend
- [ ] Build the request workspace with category selection (`GET /api/v1/categories/`), session management (`/api/v1/sessions/*`), input validation, and loading/error states.
- [ ] Show analysis results alongside original text and verified evidence highlighting.
- [ ] Add review actions for editing, confirming, rejecting, and adding requirements.
- [ ] Build prioritized clarification questions and the manual answer/re-analysis loop.
- [ ] Build the editable project brief and copy/PDF export.
- [ ] Build the evaluation/research view using actual results only.
- [ ] Add and run end-to-end checks for the main user flow.

### 4. Evaluation and research
- [ ] Create 30–50 labelled project requests across the agreed generic project categories; clearly mark synthetic examples and anonymize permitted real examples.
- [ ] Define the scoring rubric and implement a reproducible evaluation runner in `evals/`.
- [ ] Measure precision, recall, F1, evidence accuracy, unsupported-confirmed rate, ambiguity/question quality, and latency.
- [ ] Record dataset version, run date, configuration, outputs, reviewer method, and limitations.
- [ ] Recruit and interview 5–8 relevant professionals with consent-aware note/recording practices.
- [ ] Anonymize findings, summarize themes, and record product changes based on feedback.

### 5. Deployment and submission
- [ ] Deploy frontend and backend to public judge-accessible URLs.
- [ ] Run a fresh-browser smoke test against the public app and resolve issues.
- [ ] Update documentation with live test results, real evaluation numbers, and research findings.
- [ ] Prepare the required Round 2 proposal/report materials and verify official submission instructions.
- [ ] Submit before the official deadline.

## Round 2 completion bar

The project is ready only when the core request-to-brief flow works end to end, confirmed requirements have validated evidence, unresolved items are clearly presented, the evaluation and research claims are backed by actual work, and the deployed public app has been checked. The full intended scope is in [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) and [BUILD_SPEC.md](BUILD_SPEC.md).

## Future work (not Round 2 completion claims)

The planning documents reserve these as possible Round 3 improvements:

1. A client-facing clarification loop that collects answers and updates briefs.
2. Brief version history and scope-change tracking.
3. More advanced acceptance criteria and project-readiness assessment.
