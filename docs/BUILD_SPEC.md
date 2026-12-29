# BriefReady — Round 2 Build Specification

This document consolidates the technical architecture, functional modules, API contract, data schema, security rules, and Round 2 judging criteria from [objective.md](../objective.md) and [Round2_selection.md](../Round2_selection.md).

> **Note:** Everything below is the **target specification to build**. See [Status.md](Status.md) for what is actually implemented right now.

---

## 1. Round 2 Judging Criteria (100 Marks)

From the original problem statement summarized in [Round2_selection.md](../Round2_selection.md):

| Criterion | Marks | What It Means for Our Build |
| --- | --- | --- |
| Core workflow end to end | **30** | Request paste → extract → classify → evidence → questions → editable brief & copy/export works reliably |
| Technical depth and reliability | **25** | Grounded by Design, Pydantic validation, Evidence Gate, deterministic fallback, error handling, tests |
| Progress against original plan | **20** | Faithfully deliver what Round 1 proposal promised (architecture, testing plan, research plan) |
| Three promised improvements | **15** | Exact source quote highlighting; prioritized clarification & conflict detection; editable brief & checklist |
| Usability | **10** | Clean, intuitive workflow where confirmed vs unclear vs missing status is immediately obvious |
| **Total** | **100** | **75 marks** depend directly on working functionality, reliability, and following the proposal |

---

## 2. Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js + React + TypeScript |
| Styling / UI | Tailwind CSS + shadcn/ui (or consistent component library) |
| Backend | Python + FastAPI |
| Validation | Pydantic schemas |
| AI Extraction | Optional LLM API with structured JSON output (provider not fixed; e.g., Groq or equivalent) |
| Fallback | Deterministic Python rule-based extraction |
| Backend Testing | Pytest |
| Frontend E2E Testing | Playwright |
| Source Control | GitHub |
| Deployment | Public judge-accessible URLs (e.g., Vercel for frontend, Render or equivalent for backend) |

---

## 3. System Architecture & Workflow

### Product Workflow

```mermaid
flowchart TD
    S1["01 · Paste<br/>Client request input"] --> S2["02 · Analyze<br/>Extract requirements and uncertainties"]
    S2 --> S3["03 · Review<br/>Verify classifications and evidence"]
    S3 --> S4["04 · Edit<br/>Resolve gaps with human confirmation"]
    S4 --> S5["05 · Copy / Export<br/>Project brief, PDF, and client questions"]
```

### Technical Pipeline (Grounded by Design)

```mermaid
flowchart TD
    FE["Next.js + TypeScript<br/>Input, Review, Brief Editor, Evaluation UI"] --> API["FastAPI + Python<br/>Validation & Orchestration"]
    API --> RB["Rule-based Extraction<br/>Vague terms, categories & fallback"]
    API --> LLM["Optional LLM API<br/>Structured JSON candidates"]
    RB --> VAL["Pydantic Validation<br/>Schema & status enforcement"]
    LLM --> VAL
    VAL --> EG["Evidence Gate<br/>Exact quotes, offsets & conflict checks"]
    EG --> BC["Brief Composer<br/>Confirmed items & unresolved fields"]
    BC --> OUT["Editable Brief, Questions & PDF Export"]
```

**Core engineering rule:** Never return raw LLM output directly to the user as confirmed requirements. Everything must pass Pydantic validation and the Evidence Gate first.

---

## 4. Functional Modules (Round 2 Build Scope)

### Module A — Request Workspace

| ID | Requirement | Priority |
| --- | --- | --- |
| A01 | Paste long, multi-paragraph client requests | P0 |
| A02 | Support all project categories (optional selector + “Other” / automatic) | P0 |
| A03 | Input validation (empty, unusable, length limits) | P0 |
| A04 | Helpful example request templates | P1 |
| A05 | Clear and reset input | P1 |
| A06 | Analyze button and clear loading state | P0 |
| A07 | Friendly error state and retry handling | P0 |
| A08 | Preserve original request text unchanged during review | P0 |

### Module B — AI Requirement Analysis Engine

| ID | Requirement | Priority |
| --- | --- | --- |
| B01 | Feature extraction | P0 |
| B02 | Functional requirement extraction | P0 |
| B03 | Non-functional requirement extraction (performance, security, accessibility, etc., when stated) | P0 |
| B04 | Deadline and budget extraction (only if stated) | P0 |
| B05 | Constraints, dependencies, platforms, integrations, and responsibilities | P0 |
| B06 | Consistent classification: `confirmed` / `unclear` / `missing` (+ `conflict` links) | P0 |
| B07 | Ambiguous phrase detection (e.g., “modern”, “simple”, “attractive”, “ASAP”) | P0 |
| B08 | Context-aware missing information detection (no forced website-only fields) | P0 |
| B09 | Contradiction / conflict detection with explanation | P0 |
| B10 | Requirement / question priority assignment | P0 |
| B11 | Evidence-grounded output (exact quote + offsets) | P0 |
| B12 | Deterministic rule-based fallback on model failure or invalid output | P0 |

### Module C — Evidence & Review Interface

- Show original request alongside extracted requirements.
- Display exact source quote for every confirmed requirement.
- Highlight matching source text using validated character offsets.
- Confirm, edit, or reject extracted items.
- Add custom requirements manually.
- Show unresolved items separately.
- Explain conflicts and link them to involved requirements.
- Clearly distinguish AI suggestions from user-verified items.
- Prevent unsupported AI claims from silently entering the confirmed list.

### Module D — Clarification Center

- Generate questions tied to unclear and missing information.
- Prioritize questions by planning impact (with reason where useful).
- Group related questions by topic where helpful.
- Allow manual editing of questions.
- Copy questions to clipboard for sending to client.
- Allow pasting client answers back and re-running analysis (manual Round 2 loop).
- Track resolved vs unresolved questions.

### Module E — Final Brief Editor

Structured, editable brief containing relevant sections:

1. Project overview
2. Confirmed objectives / intended outcomes
3. Target audience / users / stakeholders (if known)
4. Confirmed functional requirements
5. Confirmed non-functional requirements
6. Scope and deliverables checklist
7. Constraints and dependencies
8. Timeline and budget (only if confirmed)
9. Unresolved decisions and assumptions needing confirmation
10. Client clarification questions
11. Acceptance criteria (only where supported by request or user-approved decisions)

**Exports:** Copy-to-clipboard (text) and downloadable PDF. Never present missing information as agreed scope.

### Module F — Evaluation & Research Views

- Show **real measured metrics only** (no fabricated placeholder numbers).
- Dataset size and category coverage.
- Precision, recall, F1, evidence accuracy, unsupported-confirmed rate, ambiguity performance, question relevance, analysis latency.
- Human review summary & known limitations.
- Professional interview summary (role breakdown, findings, feedback implemented).

---

## 5. Planned Frontend Screens

1. **01. Home / Workspace** (`/`) — Request input, category selector, example loader, Analyze trigger.
2. **02. Analysis Results** (`/analyze`) — Summary counts and lists of Confirmed, Unclear, Missing, and Conflicts.
3. **03. Evidence Review** (`/review`) — Original client text side-by-side with offset highlighting and confirm/edit/reject/add controls.
4. **04. Clarification Center** — Prioritized questions, copy button, client-answer re-analysis (can live as a tab/section or route).
5. **05. Brief Editor** (`/brief`) — Editable structured brief, deliverables checklist, copy text, export PDF.
6. **06. Evaluation & Research Dashboard** (`/evaluation`) — Real evaluation run metrics, human review findings, and interview insights.

---

## 6. Proposed Backend API Routes (`/api/v1`)

| Method | Route | Status | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Implemented | Health check for backend & deployment monitoring (excluded from Logfire FastAPI trace noise) |
| `GET` | `/api/v1/categories/` | Implemented | Returns the 8 supported `ProjectCategory` values (`CategoryResponse`) |
| `GET` | `/api/v1/sessions/` | Implemented | Lists all saved analysis sessions ordered by `updated_at DESC` |
| `GET` | `/api/v1/sessions/{session_id}` | Implemented | Retrieves a specific session by UUID `id` (`404` if not found) |
| `POST` | `/api/v1/sessions/` | Implemented | Creates an empty session from `session_name` with a generated UUID `id` |
| `PATCH` | `/api/v1/sessions/{session_id}` | Implemented | Partially updates session fields (`session_name`, `user_message`, `project_summary`, `requirements`, `clarification_questions`) |
| `POST` | `/api/v1/analyze` | Implemented (core LLM graph + DB persistence; Evidence Gate & fallback pending) | Analyze client request via parallel LangGraph, save/update the `analysis` table row, and return `analysis_id`, `session_id`, `elapsed_ms`, `project_summary`, `requirements`, `clarification_questions` |
| `GET` | `/api/v1/analysis/{id}` | Planned | Superseded/covered by `GET /api/v1/sessions/{session_id}` for stored rows |
| `PATCH` | `/api/v1/requirements/{id}` | Planned | Update requirement text, status, or user review decision |
| `POST` | `/api/v1/questions/generate` | Planned | Generate prioritized clarification questions from analysis & unresolved items |
| `POST` | `/api/v1/brief/generate` | Planned | Compose structured project brief from reviewed analysis data |
| `POST` | `/api/v1/brief/export` | Planned | Export project brief to PDF |
| `POST` | `/api/v1/evaluation/run` | Planned | Execute evaluation suite against labelled dataset (protect/restrict in production) |
| `GET` | `/api/v1/evaluation/results` | Planned | Retrieve latest recorded evaluation metrics |

### Current Implemented API & Agent Notes

- **Implemented request contract (`POST /api/v1/analyze`, `api/schemas/analysis.py`):**

```json
{
  "client_message": "I need a modern website for my clothing brand. It should have product listings and payment integration. I need it ASAP.",
  "project_category": "website",
  "session_id": null
}
```

- `client_message` is required (1–20,000 chars, non-whitespace validated); `project_category` is optional (defaults to `"other"`); `session_id` is optional (if provided, verifies the session exists before calling the LLM and updates that row; otherwise creates a new UUID row using `project_summary.title` as `session_name`).
- **Implemented response contract (`AnalysisResponse`):** `analysis_id` and `session_id` (both equal to the UUID `analysis.id`), `elapsed_ms`, `project_summary` (`ProjectSummary` with `ProjectCategory` `Literal`), `requirements` (`confirmed` with `R<3-hex>`, `uncertain` with `U<3-hex>`, `missing`), and `clarification_questions` (each with `Q<3-hex>`).
- **Database & ORM (`src/services/database/postgres.py`, `api/schemas/tables/analysis_table.py`):** SQLAlchemy 2.0 Async over `psycopg[binary,pool]` (`postgresql+psycopg://`) connected to Neon PostgreSQL using `DATABASE_URL` (no `NEON_API_KEY` needed). Startup runs `SELECT 1` and `Base.metadata.create_all` for table `analysis`; routes inject `AsyncSession` via `get_db_session()` (returns HTTP `503` if uninitialized).
- **Privacy alignment note:** `POST /api/v1/analyze` currently persists `user_message` (`{client_message, project_category}`) in the `analysis` table. Confirm consent/retention rules before public deployment to stay aligned with Section 7 below.
- **Schema ID strategy:** Pydantic models retain `id: str`; `question_node` and `requirement_node` strip `id` from the JSON schema passed to `with_structured_output(...)` via `schema_without_id(...)` and assign deterministic short UUID-prefixed IDs after invocation.
- **Parallel LangGraph (`src/agents/builder.py`):** `START -> project_node, question_node, requirement_node -> reducer_node -> END` (rendered to `graph.png` at repo root).
- **LLM & observability:** `ChatGroq` via cached `get_llm(temperature=0)` (`src/services/llm/groq.py`), standardized Logfire spans (`function`, `stage`, `inputs`, `status`, `elapsed_ms`, `output`; no raw `client_message` logged), LangSmith `@traceable` on all 4 nodes, and startup initialization via `configure_langsmith()` (`src/core/langsmith.py`).
- **Supported `ProjectCategory` `Literal` values (`src/agents/models/structure/analyser.py`):** `website_and_web_application`, `mobile_application`, `general_software_or_internal_tool`, `dashboard_and_data_product`, `ui_ux_or_graphic_design`, `marketing_and_content_work`, `business_or_operational_project`, `other`.

### API Design Notes

- Use Pydantic request/response models on every route.
- Return proper HTTP status codes and readable error messages.
- Keep `request_text` untouched so character offsets remain valid.
- Never leak API keys, internal system prompts, stack traces, or sensitive data in API responses.
- Protect or exclude `/api/v1/evaluation/run` from open public abuse in production.

### Example Request (`POST /api/v1/analyze`)

```json
{
  "request_text": "I need a modern website for my clothing brand. It should have product listings and payment integration. I need it ASAP.",
  "project_category": "website"
}
```

### Target Requirement Object & Evidence Rules

Combining the core fields from [objective.md](../objective.md) and [Round2_selection.md](../Round2_selection.md):

```json
{
  "id": "req_001",
  "category": "functional",
  "status": "confirmed",
  "title": "Product listing",
  "statement": "The website should include product listings.",
  "priority": "high",
  "source_quote": "product listings",
  "start_offset": 65,
  "end_offset": 81,
  "clarification_question": null,
  "confidence": 0.98,
  "user_verified": false
}
```

**Note on fields:** Standardize exact field naming (`start_offset`/`end_offset` vs `source_start`/`source_end`) when defining the Pydantic models in `backend/app/schemas/` so frontend and backend share one canonical contract.

**Evidence Gate validation rules:**

1. `source_quote` must be an exact substring of the original `request_text`.
2. Offsets must match `request_text[start_offset:end_offset] == source_quote` (choose one consistent indexing convention, 0-based half-open slice in Python).
3. Semantic check: the statement must be faithfully supported by the quote (exact substring alone is insufficient).
4. If unsupported, do **not** mark `confirmed` — reject or downgrade to `unclear` with a clarification question.
5. Never fabricate quotes, offsets, features, deadlines, budgets, or technologies.
6. Keep `user_verified` separate from AI classification, and never treat `confidence` as proof of accuracy.

---

## 7. Security & Privacy Requirements

From Round 1 proposal commitments in [Round2_selection.md](../Round2_selection.md) and [objective.md](../objective.md):

- **No permanent storage by default** for client requests.
- **No raw request logging** in server logs.
- **Optional AI with explicit user consent** (plus deterministic rule-based fallback).
- **Server-side API keys only** via environment variables (never committed to Git or sent to browser).
- **Rate limiting** on analysis endpoints.
- **Prompt injection testing** included in QA.
- **Safe `.gitignore`** covering `.env*`, caches, build outputs, and raw private interview recordings/notes.

---

## 8. Target Repository Structure

From [objective.md](../objective.md) (Section 10):

```text
BriefReady/
├── frontend/
│   ├── app/
│   │   ├── page.tsx
│   │   ├── analyze/
│   │   ├── review/
│   │   ├── brief/
│   │   └── evaluation/
│   ├── components/
│   │   ├── workspace/
│   │   ├── analysis/
│   │   ├── evidence/
│   │   ├── questions/
│   │   └── brief/
│   ├── lib/
│   └── types/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── extraction.py
│   │   │   ├── ambiguity.py
│   │   │   ├── evidence.py
│   │   │   ├── questions.py
│   │   │   └── brief.py
│   │   └── evaluation/
│   └── tests/
├── research/
│   ├── dataset/
│   ├── interview_guide.md
│   ├── interview_notes_template.md
│   └── research_report.md
├── docs/
│   ├── README.md
│   ├── PROJECT_OVERVIEW.md
│   ├── BUILD_SPEC.md
│   ├── EVALUATION_AND_RESEARCH.md
│   └── Status.md
├── README.md
├── AGENTS.md        (planned)
└── .gitignore
```

*(Note: The current backend implementation lives at `/home/vanshsharma/projects/Brid/` using `api/` + `src/` rather than `backend/app/` — see [Status.md](Status.md) for the exact checked file tree.)*
