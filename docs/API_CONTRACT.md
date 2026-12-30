# Analysis API · Phase 0

## Version boundary and migration

The existing **POST /api/v1/analyze** still returns `AnalysisResponse` from
`api/schemas/analysis.py`. It requires a DB session, sends content to Groq and
persists successful results. Keep this route and the session APIs private.
Its payload still supports optional `session_id` (1–64 characters). Its response
retains `analysis_id`, `session_id`, `elapsed_ms`, `project_summary`, grouped
`requirements.{confirmed,uncertain,missing}` and `clarification_questions`.

**Intentional behavior change:** omitted consent now means false. With a DB
session available, false returns 409 before the graph or persistence. No DB can
produce 503 first, even before body validation. Invalid bodies normally return 422.
Clients must collect explicit per-request consent before sending true. Never set it
automatically to restore old behavior. Surrounding source whitespace now survives.
Use `client_message`. The older `request_text` example is obsolete.

**POST /api/v2/analyze** is reserved for Phase 2. It is not mounted or advertised
in current OpenAPI. The examples below are synthetic contract fixtures. The
frontend should use them during Phase 1 and switch to v2 in Phase 3. No v1
response should be cast to v2. Retire private v1 only after its clients migrate.

## Canonical request

`api.schemas.analysis.CanonicalAnalysisRequest` forbids extra fields, including session IDs.

```json
{
  "client_message": "Build a modern website with a contact form.",
  "project_category": "website_and_web_application",
  "ai_consent": false
}
```

Message length is 1–20,000 Unicode code points. Reject all-whitespace messages
without trimming valid source. Category is a 1–100 character hint, default
`other`, trimmed with whitespace-only hints mapped to `other`. Prefer the IDs
from GET /api/v1/categories/. Consent is a strict JSON boolean defaulting to false.

## Canonical response

`api.schemas.canonical.CanonicalAnalysisResponse` defines the wire shape.
This partial extraction fixture illustrates the contract, not model performance.

```json
{
  "analysis_id": "demo-1",
  "original_text": "Build a modern website with a contact form.",
  "processing_mode": "rules",
  "project_summary": {
    "category": "website_and_web_application",
    "title": "Website",
    "description": "Website with a contact form.",
    "objectives": [],
    "target_audience": null,
    "timeline": null,
    "budget": null
  },
  "requirements": [
    {
      "id": "r1", "category": "functional", "status": "confirmed",
      "statement": "Contact form", "source_quote": "contact form",
      "start_offset": 30, "end_offset": 42,
      "clarification_question": null, "priority": "high",
      "scope_qualifier": "required", "provenance": "source"
    },
    {
      "id": "r2", "category": "non_functional", "status": "unclear",
      "statement": "Modern design", "source_quote": "modern",
      "start_offset": 8, "end_offset": 14,
      "clarification_question": "Which design references should we follow?",
      "priority": "medium", "scope_qualifier": "unknown", "provenance": "source"
    }
  ],
  "conflicts": [],
  "clarification_questions": [
    {"requirement_ids": ["r2"], "question": "Which design references should we follow?", "priority": "medium"}
  ],
  "deliverables_checklist": ["r1"],
  "draft_brief": "Website with a contact form. Design and timeline to be confirmed.",
  "warnings": [],
  "elapsed_ms": 12.5
}
```

- `analysis_id` identifies one execution. `original_text` must equal the request.
  Processing modes are `rules`, `ai_assisted` and `rules_fallback`. Warnings are
  safe user-facing strings. Duration is finite nonnegative milliseconds.
- Reuse ProjectSummary and RequirementCategory from `src/agents/models/structure/analyser.py`.
  A requirement uses `confirmed`, `unclear` or `missing`, with a nonblank statement,
  nullable clarification question and high, medium or low priority.
- Source items carry an exact nonblank quotation and both offsets. Missing items
  use `gap` provenance and three null evidence fields. A human decision uses
  `human` and null evidence. Keep the original source record separate. Never treat
  an AI assertion as human approval.
- Scope is `required`, `excluded`, `optional`, `conditional` or `unknown`.
  Confirmed items cannot have unknown scope. Exclusions stay negative.
  The checklist contains unique IDs of confirmed required deliverables only.
  Render the referenced statement, never a separately invented label.
- A conflict has `requirement_ids` (at least two distinct unclear items) and
  `explanation`. Keep both sides unresolved until human confirmation.
  Questions reference existing IDs, highest priority first, at most five.
- IDs are opaque and unique within a response. The Phase 0 adapter derives stable
  UUIDs from source start and quotation or gap field, independent of random model
  IDs. Identical anchors collapse to one candidate. Stability applies to unchanged
  anchors, not edits to the text. Split multi-claim spans in Phase 2.

## Phase 3 manual clarification

The workspace keeps the immutable original and subsequent answers in separate
in-memory records. Let users enter an answer against a question, rerun analysis
and review the resulting changes. The current request forbids extra keys. Use a
separate stateless analysis of the answer as its own message with fresh consent
for any external processing. Never concatenate it into the original. Keep answer
offsets local to that response. Match decisions to the selected question and
original requirement IDs in the workspace, with explicit review before approval.

In the combined view, preserve the original evidence and show later decisions
as `human` with null original quote and offsets. Require approval before changing
the brief or checklist. Unresolved conflicts stay in `conflicts`, linking
`unclear` items. Conflict is never a fourth requirement status. On resolution
retain the original source separately and remove the resolved link from active
conflicts. No saved sessions, shared client portal or version history are needed.

## Character offsets

Count Unicode code points from zero with exclusive end. Never trim, normalize,
collapse spaces or rewrite line endings between submission and display. For
`" 🚀\r\nCafé "`, `[4,8)` is `Café`. The emoji counts once, CR and LF separately.
A combining mark counts separately from its base. Preserve the submitted JS
string in memory, since a textarea may normalize newlines on input.

Python checks `text[start:end] == source_quote`. JavaScript must use
`Array.from(text).slice(start, end).join("")`. DOM and string slicing APIs
that require UTF-16 units should convert each boundary with
`Array.from(text).slice(0, boundary).join("").length`. In the example those
boundaries are 5 and 9. Render text nodes and highlight only after matching.

## Processing sequence and verification boundary

1. Validate input and strict consent.
2. Preserve the exact original string throughout the request.
3. Extract explicit facts, vague wording and relevant missing decisions using local rules across all eight categories. A category hint never implies a website requirement.
4. Only with opt-in and available configuration run the existing Groq/LangGraph
   branches. On timeout or malformed output return rules with a warning.
5. Match source quotes and compute offsets. Phase 0's `api.analysis_mapping.map_candidates`
   skips absent or repeated quotes with warnings and maps legacy uncertain and
   confirmed items to unresolved candidates. It never auto-confirms a paraphrase.
6. Check each claim against its surrounding clause and source meaning before promotion.
7. Preserve exclusions, identify optional and conditional scope, and link conflicts.
8. Rank and deduplicate clarification questions for unresolved decisions.
9. Compose the draft only from validated confirmed facts and clearly approved
   decisions. Label unresolved sections “To be confirmed”.
10. Produce the eligible deliverable ID list.
11. Support accessible review, highlighting, edits and separate clipboard actions.

Steps 3–11 are future workflow requirements. The schema validates structure,
references and exact spans, not semantic truth, completeness, summary or draft
faithfulness. The adapter is isolated from v1. Phase 2 must verify these semantics
and compare the response with its request before returning v2. Public analysis
must not depend on an account, database, provider key or permanent storage.
Exclude or protect session routes and remove content telemetry before public release.

## Backend route inventory

Implemented means present in the backend. See [progress](PROGRESS.md) for test
coverage. Deferred v1 ideas are historical alternatives. Keep evaluation execution
private if introduced. The public workflow must avoid legacy persistence.

| Method | Route | Status | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Implemented | Health check for backend & deployment monitoring (excluded from Logfire FastAPI trace noise) |
| `GET` | `/api/v1/categories/` | Implemented | Returns the 8 supported `ProjectCategory` values (`CategoryResponse`) |
| `GET` | `/api/v1/sessions/` | Implemented | Lists all saved analysis sessions ordered by `updated_at DESC` |
| `GET` | `/api/v1/sessions/{session_id}` | Implemented | Retrieves a specific session by UUID `id` (`404` if not found) |
| `POST` | `/api/v1/sessions/` | Implemented | Creates an empty session from `session_name` with a generated UUID `id` |
| `PATCH` | `/api/v1/sessions/{session_id}` | Implemented | Partially updates session fields (`session_name`, `user_message`, `project_summary`, `requirements`, `clarification_questions`) |
| `POST` | `/api/v1/analyze` | Implemented (core LLM graph + DB persistence; Evidence Gate & fallback pending) | Analyze client request via parallel LangGraph, save/update the `analysis` table row, and return `analysis_id`, `session_id`, `elapsed_ms`, `project_summary`, `requirements`, `clarification_questions` |
| `GET` | `/api/v1/analysis/{id}` | Deferred | Superseded/covered by `GET /api/v1/sessions/{session_id}` for stored rows |
| `PATCH` | `/api/v1/requirements/{id}` | Deferred | Update requirement text, status, or user review decision |
| `POST` | `/api/v1/questions/generate` | Deferred | Generate prioritized clarification questions from analysis & unresolved items |
| `POST` | `/api/v1/brief/generate` | Deferred | Compose structured project brief from reviewed analysis data |
| `POST` | `/api/v1/brief/export` | Deferred | Export project brief to PDF |
| `POST` | `/api/v1/evaluation/run` | Deferred | Execute evaluation suite against labelled dataset (protect/restrict in production) |
| `GET` | `/api/v1/evaluation/results` | Deferred | Retrieve latest recorded evaluation metrics |

### Legacy integration details

- `api/routes/auth_routes.py` uses `api/schemas/sessions.py`. Creation takes
  `session_name` and returns 201. Empty patches return 400 and absent IDs return
  404. A supplied analysis session ID is checked before inference. Otherwise
  v1 creates a UUID row named from the summary title. Both response IDs equal
  the row ID. It stores the message and category in `user_message`. AI consent
  does not authorize retention.
- `src/agents/builder.py` runs project, question and requirement nodes in
  parallel before reduction. The cached graph uses `ainvoke`. The two list
  nodes remove IDs with `schema_without_id` before structured generation and
  assign random three-hex UUID fragments prefixed R, U or Q afterward.
  `src/services/llm/groq.py` caches ChatGroq with default temperature 1.0.
- Logfire spans include function, stage, inputs, status, elapsed time and output.
  Redact outputs containing quotations. All four nodes use LangSmith tracing.
- Category IDs from `ProjectCategory` are `website_and_web_application`,
  `mobile_application`, `general_software_or_internal_tool`,
  `dashboard_and_data_product`, `ui_ux_or_graphic_design`,
  `marketing_and_content_work`, `business_or_operational_project` and `other`.

### API safeguards

Use Pydantic request and response models on every route. Return readable errors
with appropriate HTTP status codes. Never expose keys, prompts, stack traces or
sensitive data. Validate schema and source meaning before confirmation. Reject
unsupported assertions or downgrade them to unclear with a question when a valid
span exists. Never fabricate quotes, offsets, features, dates, budgets or technology.
Model confidence alone cannot establish support.
