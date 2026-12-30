# Analysis API · Release feature freeze

## Version boundary and migration

The disabled legacy **POST /api/v1/analyze** implementation returns `AnalysisResponse` from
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

**POST /api/v2/analyze** is mounted and included in OpenAPI. It requires no
account, database or provider key. Validation errors return 422 without input
values. Unexpected failures return a generic 500. The examples below are
synthetic fixtures. The workspace submits to the same-origin v2 proxy. No v1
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
  anchors, not edits to the text. Rules split independent clauses where modifiers can be preserved.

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
3. Extract literal clauses and vague phrases using local rules. Prefer a specific supported category hint, otherwise infer a category or use `other`.
4. Check exact code-point spans, literal statements, ambiguity and scope qualifiers. Repeated source occurrences have distinct offsets.
5. Link possible conflicts and mark both sides unclear. Keep separate milestones distinct where identifiable.
6. With explicit consent and configuration, run only the shared LangGraph requirements branch. In private review the provider receives the original text, category and extracted review units with their local status and scope. No previous client replies or draft history are attached. The provider timeout is six seconds with no retries. The graph has a ten-second timeout and a recursion limit of three.
7. Map suggestions through `api.analysis_mapping.map_candidates` and verify against local evidence. Reject unanchored or ambiguous model spans and expanded claims. AI can flag uncertainty but cannot add mandatory work.
8. Add category-specific gaps and rank up to five distinct questions, with contradictions before other gaps.
9. Compose confirmed scope, exclusions and open decisions separately. Use “To be confirmed” for unresolved scope.
10. Return unique checklist IDs only for confirmed required functional or integration work from the source. Keep constraints and preferences out of automatic deliverables. A reviewer may explicitly add an approved required human decision.
11. Review results in the workspace and explicitly approve the brief and attached checklist before copying or printing. Question copy is independent. Review state and the approval are browser memory only.

Without consent the mode is `rules`. Accepted structured review uses
`ai_assisted`. Skipped or failed opt-in processing returns `rules_fallback`
and a warning. The authenticated backend can include a fixed diagnostic code in
the warnings array. The Next.js proxy converts it to plain language before
returning the response to the browser. Examples include `candidate_schema`, `quote_missing`,
`quote_ambiguous`, `claim_rewritten`, `duplicate_status`, `invalid_offsets`,
`clause_mismatch`, `partial_clause`, `scope_mismatch`, `provider_limit` and
`timeout`. Never include exception details or submitted text in diagnostics.
Provider offsets are not trusted. Compute offsets from a unique literal
occurrence and verify the full slice before comparing local punctuation
boundaries. Recognized instruction-like text is skipped and disables AI.
Local rules leave passages over 1,000 code points without sentence breaks
unresolved. Beyond 128 source items the service warns, leaves the reviewed
subset unresolved and skips AI. These English heuristics cannot establish
general semantic entailment or guarantee complete extraction.

The v2 route suppresses instrumentation and avoids persistence. The application
does not configure Logfire export or LangSmith at startup. The shared model
branch disables tracing and has no checkpointer. Provider processing and
retention are subject to Groq’s policies. Only opt in with suitable data.

## Backend route inventory

In production only GET /health is anonymous on the backend. Other routes require server authentication before request parsing.
Interactive docs, Redoc and the OAuth redirect are disabled. The OpenAPI
document lists the three business and support operations.

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/health` | Liveness metadata |
| GET | `/api/v1/categories/` | Eight category IDs |
| GET | `/openapi.json` | Authenticated schema |
| POST | `/api/v2/analyze` | Stateless canonical analysis |

The frontend serves `/`, `/workspace`, `/evaluation`, framework assets and
only one application API operation, `POST /api/v2/analyze`. Requests and
individual answers travel separately through that handler. It forwards the
validated JSON body without browser credentials or forwarding headers. The
destination comes only from server configuration. Redirects are refused.
The handler checks the response schema, original text and consent mode,
limits response reads to 2 MiB and returns no upstream error bodies.
Both hops send `Cache-Control: no-store`. The browser keeps review state in
memory. User-directed clipboard and printing actions can produce local copies.

## Production controls

- Set `APP_ENV=production`, `ENABLE_LEGACY_ROUTES=false`, `DEBUG=false` and
  `CORS_ORIGINS=[]`. Omit DB and telemetry credentials. Set server-side
  `GROQ_API_KEY` only for optional review. Never put secrets in public variables.
  Debug responses are disabled. Optional CORS allows exact HTTP(S) origins,
  GET/POST and Content-Type without credentials. Wildcards are ignored.
- Set the Next.js server variable `BRIEFREADY_API_ORIGIN` to a trusted HTTPS
  origin with no credentials, query, fragment or subpath. Restrict egress
  to the intended upstream. Keep `BRIEFREADY_LOCAL_TEST` unset. The Playwright
  runner explicitly allows HTTP on 127.0.0.1 for its isolated production build.
- Accept UTF-8 JSON without content encoding. Cap both hops at 262,144 bytes,
  and retain the 20,000-code-point message limit. Invalid bodies, excessive
  size and wrong media type receive 400/422, 413 and 415 respectively.
  Duplicate JSON keys are rejected. Backend body reads time out at 10 seconds.
  Next.js limits upload reading to 10 seconds and the upstream call to 90 seconds.
  The Vercel function allows 120 seconds and the browser waits up to 125 seconds.
  User cancellation remains available. No analysis is retried automatically.
- Each FastAPI worker tracks up to `RATE_LIMIT_CLIENTS=4096` transport peers.
  `REQUESTS_PER_MINUTE=60` applies per peer in a fixed window from its first
  analysis request, including invalid submissions. Expired entries are removed
  on the next request. At capacity, new peers wait until the earliest expiry.
  Opt-in requests reserve one of `AI_MAX_CONCURRENT=4` slots and at most
  `AI_PER_CLIENT=2` per peer. HTTP 429 includes a Retry-After delay in seconds.
  Slots are released on completion, cancellation or failure.
- Require authenticated HTTPS ingress to Uvicorn for everything except health. Use `--no-proxy-headers --no-access-log` as in
  the Makefile. The backend sees the immediate peer, so visitors behind one
  Next.js server share its quota. Counters reset on restart and are independent
  across workers and serverless instances. Before public use, configure the
  trusted edge to strip client forwarding headers, enforce a 256 KiB body cap
  before buffering, bound uploads to 10 seconds, limit POST analysis to
  60/minute per edge-verified client IP and apply a shared cost/concurrency
  budget across replicas. Use one backend worker for the stated global cap
  until a shared gate exists. Reject unauthorized direct backend requests. Do not cache API
  responses or capture bodies, sensitive headers or query strings in logs,
  error reporting, session replay or platform tracing.
- Terminate TLS at trusted ingress. Enable HSTS only after HTTPS validation.
  Pages use fresh script nonces and dynamic rendering. Inline CSS remains
  allowed for UI styles. Confirm the deployed CSP, frame denial, no-sniff,
  no-referrer and permissions headers and disable platform debug pages.

### Production handoff

Deploy the approved Phase 5 revision of `main` on both hosts. **Do not expose the backend from b690c05**, which lacks service authentication. Use synthetic messages during verification. Free hosting is for the competition demo. Check account eligibility and free usage limits before creating services. Do not enable paid add-ons or overages.

#### 1. Render

Create a Python 3 Web Service from `VashuTheGreat/BriefReady`. Use branch `main`, blank root, Singapore, Free, one instance, auto-deploy off and health check `/health`. Choose an available name such as `briefready-api`. The root lockfile enables [uv](https://render.com/docs/uv-version). Pin [Python](https://render.com/docs/python-version) and uv to the locally verified versions. Let Render supply PORT and RENDER.

Build command

```sh
uv sync --frozen --no-dev
```

Start command

```sh
.venv/bin/python -m uvicorn api.main:app --host 0.0.0.0 --port "$PORT" --workers 1 --no-access-log --no-proxy-headers --limit-concurrency 64
```

Render environment

```dotenv
PYTHON_VERSION=3.14.7
UV_VERSION=0.12.9
APP_ENV=production
DEBUG=false
ENABLE_LEGACY_ROUTES=false
CORS_ORIGINS=[]
LANGSMITH_TRACING=false
LOGFIRE_SEND_TO_LOGFIRE=false
REQUESTS_PER_MINUTE=60
AI_MAX_CONCURRENT=4
AI_PER_CLIENT=2
GROQ_MODEL=openai/gpt-oss-120b
```

Separately set `BRIEFREADY_PROXY_SECRET` on both hosts to the same 32 random bytes encoded as 64 lowercase hexadecimal characters. Generate once in a password manager or privately with `openssl rand -hex 32`. Never paste it into chat, source, build commands or browser settings. Use a unique secret independent of Groq. Production rejects missing or malformed configuration with 503 including the health probe. Render rejects non-production mode at startup. The server compares exactly one Authorization bearer header in constant time. No browser credential is forwarded. Rotate both copies together and redeploy both services if exposed.

Leave database, tracing and Groq credentials unset. Rules are the default. Only after separate approval and quota verification, set `GROQ_API_KEY` on Render alone for consented review. Without a key opt-in falls back to rules. No live inference is required for deployment.

Wait for a healthy deployment. Open the assigned HTTPS URL followed by `/health` and confirm 200 and production. A direct POST to `/api/v2/analyze` without authorization and GET `/openapi.json` must return 401. Stop if either succeeds. Retain the exact HTTPS origin without a path.

#### 2. Vercel

Import the same repository on Hobby with production branch `main`, root `frontend`, Next.js, Node 22.x, default output directory, Fluid compute on. Leave files outside the root excluded. [vercel.json](../frontend/vercel.json) sets `npm ci`, `npm run build` and Singapore (`sin1`). No start command. Set Production only:

- `BRIEFREADY_API_ORIGIN` to the actual Render HTTPS origin.
- `BRIEFREADY_PROXY_SECRET` as a Secret matching Render.

Keep `BRIEFREADY_LOCAL_TEST`, public copies of these variables, provider keys and all DB credentials unset. Preview deployments have no production access. Check the selected commit before deploying. Add a [WAF rate limit](https://vercel.com/docs/vercel-firewall/vercel-waf/rate-limiting) for POST to `/api/v2/analyze`, fixed window 60 requests per 60 seconds by IP, deny excess requests. Backend peer limits may be shared by multiple visitors. The application enforces body and read limits after platform ingress. Verify edge buffering, log privacy and rate limits separately. Do not accept confidential traffic with unverified host controls.

After 15 minutes idle [Render Free](https://render.com/docs/free) can need about a minute to wake. Check a cold request as well as a warm one. A platform timeout or HTML response may require a manual retry. Before demonstrating, open health once and confirm readiness. Do not use keep-alive automation. [Fluid compute](https://vercel.com/docs/functions/configuring-functions/duration) supports the configured function duration.

#### Hosted release check

Check both deployed revisions against the approved commit. Verify externally in a signed-out browser.

1. Check TLS, CSP, framing policy and 200 on all three pages. Check Render health and unauthorized rejection again. Confirm the browser calls only the Vercel origin and sees no server credentials.
2. Paste a synthetic request containing an exclusion and conflicting dates. Verify unchecked consent, rules mode, exact evidence, human resolution, separate question copy, approved checklist and PDF on desktop and phone.
3. Reject a finding after a manual edit. Confirm clipboard and native printing stay locked until reconciliation. Check retry after network interruption. Reload to check that the text clears.
4. Verify no-store headers, sanitized platform logs and edge limits. If checks fail, suspend the exposed service or restore a verified authenticated pair. Never revert to an unauthenticated public backend. Keep the recorded demo available.

## Isolated and deferred routes

Only the exact combination `APP_ENV=development` and
`ENABLE_LEGACY_ROUTES=true` mounts legacy operations and initializes the DB.
This private mode is for isolated synthetic development only. It has no
session ownership enforcement. Its persistence and content-bearing legacy
instrumentation block public exposure. Never enable it on a public host.

| Method | Route | Status | Purpose |
| --- | --- | --- | --- |
| GET | `/api/v1/sessions/` | Disabled | List sessions |
| POST | `/api/v1/sessions/` | Disabled | Create session |
| GET | `/api/v1/sessions/{session_id}` | Disabled | Retrieve session |
| PATCH | `/api/v1/sessions/{session_id}` | Disabled | Update session |
| POST | `/api/v1/analyze` | Disabled | Legacy graph and persistence |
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
