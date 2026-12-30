# BriefReady verification log

31 December 2026 · Hosted semantic hotfix · branch `fix/hosted-semantic-correctness` · base `fe915d8`.
See [master plan](MASTER_PLAN.md) for owners, priorities, dependencies and acceptance criteria.
Current status appears first. Phase 0 started at `1883d2d`.

| Task | Actual status | Evidence |
|---|---|---|
| 0.1 | Verified | Clean feature branch before edits. HEAD matched audit commit and local main. Origin points to VashuTheGreat/BriefReady. No fetch or remote changes. |
| 0.2 | Written and checked | AGENTS.md, MASTER_PLAN.md, PROGRESS.md and API_CONTRACT.md. Older documentation retained. |
| 0.3 | Verified locally | Frozen setup, FastAPI import, Uvicorn startup and shutdown, HTTP checks and configuration tests below. |
| 0.4 | Verified at contract level | Models, adapter, v1 consent guard, schema examples and compatibility tests. Route added in Phase 2. |
| 0.5 | Documented | Eleven processing steps, privacy boundaries and migration in API_CONTRACT.md. Backend steps implemented in Phase 2. |
| 0.6 | Passed | 13 unittest cases passed, zero failures, errors or skips. |
| 1.1 | Verified locally | Production build and browser checks passed for all three routes. |
| 1.2 | Verified locally | Keyboard review, examples, input validation, reset, consent and fixture schemas checked. |
| 2.1, 2.2, 2.3 | Verified locally | Stateless v2, local rules, evidence checks, conflicts, questions, checklist, draft and mocked provider review. |
| 3.1 | Verified locally | Same-origin v2 requests, all eight categories, modes, errors, retry and Unicode evidence. |
| 3.2 | Verified locally | Conflicts, review, checklist, editing, separate clipboard actions and recovery. |
| 3.3 | Verified locally | Separate answer analysis, explicit scope approval, human provenance and retained original evidence. |
| 3.4 | Verified locally | Chrome print styles and PDF generation with current edited text and checklist. |
| 4.1 | Locally verified | Legacy isolation, stateless startup, request limits, consent, proxy, CSP, headers and logging. Hosting controls outstanding. |
| 4.2, 4.3 | Verified locally | Four synthetic cohorts, all eight categories. Three paired reviews accepted. 12 live G-Eval batches completed after the earlier 404. |
| 4.4 | Materials prepared | Consent, timed tasks, questionnaire and blank template ready. Zero participants recorded. |
| 5.1 | Local verification passed | Render and Vercel configuration prepared. Hosted checks pending. |
| 6.1, 6.2 | Pending review | Local demo, report and source snapshot prepared. No deployment or submission performed. |

## Task 5.1 · Hosted semantic hotfix · 31 December 2026

Reproduced a wrapped feature list losing the governing request and a historical deadline entering the schedule. The corrected local fallback retains four deliverables, links the full unresolved schedule to the delivery question and preserves exact source spans. A nested platform unit could be mistaken for a partial parent clause. Mocked review accepts the exact unit and still rejects unsupported fragments. The production provider payload was unavailable, so the exact rejected candidate is unknown.

Local checks passed for 74 Python tests (also 96 pytest subtests), 14 frontend units and 35 production Chrome tests, including highlighting and clipboard export. TypeScript, ESLint, Ruff, Next.js build and whitespace checks passed. All four inspected rules cohorts reproduced saved counts across 68 requests. Historical results and DeepEval scores are unchanged. No external AI calls or deployment. Hosted retest pending.

## Phase 5 · 30 December 2026

- Task 5.1. PR #4 merged at `b690c05`. The [Render and Vercel handoff](API_CONTRACT.md#production-handoff) requires the subsequent authenticated backend and proxy revision on main. No hosted services provisioned or verified.
- Python 3.14.7 and uv 0.12.9 installed the frozen production dependencies into an isolated environment from cache. A clean frontend-only npm install from cache and production webpack build passed on Node 22.24.0. The generated function manifest specifies 120 seconds. No server variable names were found in static client bundles.
- 117 checks passed. Python 70 (same pytest suite with 85 subtests), frontend units 13, production Chrome 34. TypeScript, ESLint, Ruff and Git whitespace checks passed. Tests covered missing, invalid and duplicate authorization, invalid Render mode, protected schema, anonymous health and proxy replacement of client credentials. No external inference or database access.
- A separate loopback Chrome check delayed the isolated backend by 61 seconds. One analysis returned HTTP 200 in rules mode in 61.109 seconds. Real cold starts, firewall behavior, platform logs, HTTPS and signed-out hosted use still need verification.

## Semantic evaluation · 30 December 2026

- Task 4.3. Used all 12 approved Groq evaluator requests on nine synthetic cases. [Scores and limitations](EVALUATION_AND_RESEARCH.md#deepeval-semantic-review--30-december-2026) cover four custom G-Eval criteria, matched rules and assisted outputs and six rules challenges. All batches met 0.80. No new product inference or independent holdout. Earlier deterministic results preserved.
- Tasks 4.2 and 4.3. 114 checks passed locally. The 68 Python tests include 12 evaluation tests. Pytest repeated the same suite with 85 subtests. Frontend passed 13 unit and 33 production Playwright tests including semantic views at 320, 390 and 1440 px. TypeScript, ESLint, Ruff and production build passed. Research and hosted verification remain pending.

## Final polish · 30 December 2026

- Tasks 3.1–3.4. Shortened the mobile answer review, kept the decision button in view, restored focus from the evidence panel and clarified checklist inclusion and approval. First-run results lead the dashboard with expandable scoring details.
- Tasks 4.1–4.3. All 110 existing checks plus one new mobile regression passed. Python unittest and pytest each exercised the same 66 tests. Pytest also reported 85 subtests. Frontend units 13/13 and production Playwright 32/32 in 40.1 seconds. Eight widths, 12 axe scans without reported violations. Build, TypeScript, ESLint, Ruff and whitespace checks passed. Regression coverage includes scope polarity, retractions, disputed counts, conditionals, stale clipboard and native print, and all 150 lines of the long PDF.
- Task 4.3. Groq evaluator configuration corrected and 12 SDK mock checks passed offline. No new external inference or evaluator scores. See [evaluation](EVALUATION_AND_RESEARCH.md#evaluator-configuration-review--30-december-2026).
- Tasks 5.1–6.2. Production captures under ignored `frontend/tests/artifacts/polish/`. Local review materials under ignored `submission-local/final/`. Public checks in [deployment handoff](API_CONTRACT.md#production-handoff) await approval. No public deployment, external submission or new research findings.

## Competition release sprint · 30 December 2026

- Tasks 2.2–3.4. Fixed negative contractions, contrast boundaries, conditional dependencies, withdrawn items, disputes over quantities, budget and dates, and duplicate task wording. Require human resolution. Brief, clipboard, preview and print share a revision with an attached checklist. Manual edits survive review changes. Reopen comparison before approval. Literal wording checks cannot prove that a paraphrase is safe.
- Tasks 4.1–4.3. Python 3.14 unittest and pytest each ran the same 66 tests successfully, with 85 pytest subtests. Ruff, TypeScript, ESLint, 13 frontend unit tests, production webpack build and Git whitespace checks passed. Next 16.5.3 Turbopack served /evaluation with HTTP 200. Credential-free production Chrome passed 31/31 in 38.1 seconds. An automated two-request journey took 1,543 ms. See [measurements](EVALUATION_AND_RESEARCH.md#release-measurements--30-december-2026) for the four datasets, all historical failures, three approved Groq analyses, and one failed judge call. No further inference authorized.
- Browser iterations. Updated the example journey after replacing the landing sample. Condensed mobile input and consent, removed a premature back link and refined question and revision emphasis. Scoped comparison tests to the expanded panel. Verified the four-page print output includes all 150 lines after correcting a screen-media test override. A nonstandard CSS zoom simulation stalled on dialog activation. Actual 200% root text scaling and a 640 × 450 effective viewport both completed approval. No full screen-reader or physical-device certification.
- Production captures at 320, 375, 390, 768, 820, 1024, 1440 and 1920 CSS pixels. Twelve axe scans at 1440 and 390 had zero reported violations. The final screenshots, empty/loading/error states and PDFs are ignored under `frontend/tests/artifacts/finalSprint/`. Mobile question lists and evaluation remain long. Local font preload reduced summed initial landing layout shifts from 0.131 to 0.0002 in two isolated samples. Homepage, workspace and evaluation returned 200 with script transfer sizes 258,298 / 213,536 / 159,781 bytes and zero third-party requests. Static output about 1.7 MiB. Lighthouse unavailable. These are local samples, not field performance estimates.
- Security smoke. V1 isolation, no DB startup, strict consent, malformed requests, no-store responses, CORS, CSP, peer limits, AI slots, inert HTML, prompt filtering and browser storage checks passed. A double-click issued one POST. Eight additional synthetic spot checks kept withdrawn, excluded, disputed and conditional items out of automatic tasks. Host-level HTTPS, origin ACLs, shared limits, retention and logging remain unverified.
- Tasks 4.4–6.2. No verified human participants. Updated the blank study sheet. Team-reported contributions and implementation AI disclosure are in README. Local review bundle under ignored `submission-local/`. Recorded demo before the final display font preload. Verify roles, licensing, eligibility, deadline and organizer-specific fields before publication.

### Requirement traceability and release decision

| Official or proposal requirement | Local evidence | Status |
|---|---|---|
| Core paste, review, resolve and copy, proposal pp. 1 and 3 | Workspace, v2 engine, independent questions, editable brief, approval and export browser journeys | Verified locally, human checking essential |
| Problem research and 5–8 professional interviews, p. 2 | Context in proposal, consent protocol and blank template | Interviews and recurring field findings pending |
| 12–20 requests, paired time and clarity, pp. 2 and 5 | Labelled synthetic sets and counterbalanced study plan | Automated evaluation complete, manual comparison absent |
| Illustrative website request and missing decisions, p. 3 | Judge case 1, exact vague quotes, visitor actions, pages, cost, schedule and ownership | Verified locally |
| Stack, schema, length, exact offsets, optional AI, conflict prioritization and fallback, p. 4 | Typed Next client, FastAPI, Pydantic, LangGraph, provider and security tests | Local pass, no measured AI quality gain |
| Original improvement 1, p. 5 | Unicode tests, source and archive highlighting, first lock 60/60 exact | Verified locally |
| Original improvement 2, p. 5 | Conflict selection and custom decisions, linked priority questions and multiple replies | Verified with limits, first lock 5/6 conflicts |
| Original improvement 3, p. 5 | Review, rejection, keyboard copy, checklist and native print tests | Verified locally, arbitrary edits remain human responsibility |
| Accuracy goals and failure analysis, p. 5 | Dashboard and frozen lock, first recall 91.8%, three unsupported confirmations | Safety goal missed on first run, inspected replay only |
| Privacy, consent, accessibility and content handling, pp. 4–5 | Security suite, eight widths, keyboard and axe | Hosting verification and human validation pending |
| Build window, individual roles, reuse, architecture, libraries and disclosures, pp. 4–5 | Git, README, API controls, report | Member sign-off and event window confirmation pending |
| Judge-accessible GitHub and working delivery, pp. 4–5 | Public older branch plus candidate package and local video | Updated public source, deployment and submission pending |
| Separate future improvements | [Three proposals](MASTER_PLAN.md#scope-and-scoring) with technical tests | Proposed only |

### Simulated judging after the sprint

| Area | Strict | Reasonable | Best case | Reasons for deductions |
|---|---:|---:|---:|---|
| Workflow / 30 | 25 | 27 | 28 | Combined preview and deadline, heuristic scope matching, manual reconciliation |
| Depth and reliability / 25 | 19 | 21 | 23 | First-run scope errors, no successful external evaluator or hosted checks |
| Plan / 20 | 14 | 15 | 16 | No participants, paired timing, clarity data or live deployment |
| Improvements / 15 | 12 | 13 | 14 | Three original demos and three future proposals, limited external evidence and untested approval architecture |
| Usability / 10 | 7 | 8 | 9 | Long mobile review, multi-step approval, limited assistive-technology evidence |
| Total | 77 | 84 | 90 | Baseline 69 / 78 / 84. Conditional on judge access. No ranking prediction. |

Conditional go for a supervised local demonstration. Hold public release until the access and privacy gates pass. Suggested PR from `feat/siddharth-round2` to `main` after review, titled “Reconcile disputed scope and protect reviewed brief exports”. Include the verification above, fresh failures, current limitations and rollback instructions. No remote actions or submission authorized.

## Release correction and feature freeze · 30 December 2026

- Tasks 4.2 and 4.3. Kept subjective tone and unclear constraints open,
  split explicit compound deliverables into distinct source spans and
  restricted automatic checklist eligibility in composition and both validators.
  Explicit human review remains available.
- Verified all historical aggregates and the frozen dataset are unchanged.
  On the same 12 previously inspected requests the scorer flagged 0/38
  unsupported confirmations and 0/18 invalid tasks. One extra platform
  confirmation remains unaligned. This is regression evidence only.
  [Evaluation details](EVALUATION_AND_RESEARCH.md#25-release-correction--previously-inspected-cases)
  preserve the first run and the subsequent measurements separately.
- Backend 59/59, frontend units 13/13 and production Chrome 28/28 in 35.2 s.
  The automated judge journey took 1,477 ms. The new browser test checked
  separate checklist entries, tone evidence and the open decision in the brief.
  Production build, TypeScript, ESLint, Ruff, Git whitespace, security checks
  and all eight viewport checks passed. No live Groq calls.
- Features frozen. Phase 5 requires deployment approval and verification of
  private backend ingress, production origins and TLS, shared limits, secret
  handling, log redaction, browser policies and a fresh public rules-only
  paste-to-copy check. No deployment performed.

## Phase 4E · 30 December 2026

Continued from the uncommitted 4B–4D changes at `fd71966`.
The [evaluation record](EVALUATION_AND_RESEARCH.md) separates historical
results, the current 20 development cases and the first 12 holdout cases.

- **4.2.** Added fixed AI fallback diagnostic codes and checked private
  structured schema, exact clause punctuation, duplicate status, Unicode,
  excluded scope and sanitized errors with synthetic mocks. No Groq calls.
  Historical failures cannot be attributed to a specific cause.
- **4.3.** Reviewed all 34 uncredited prompts. Project-specific questions
  and prioritization raised development relevance from 53/87 to 55/84.
  The frozen holdout scored 45/57 recall and 1/38 unsupported confirmations,
  with two further confirmations unaligned. Both proposal targets were missed.
  These are the original measurements before the release correction.
- **4.4.** Participation remains pending. A fresh Chrome context ran the
  example, selected ASAP, approved a specific date, checked the human decision,
  copied the brief and opened Evaluation. Both requests used rules without
  consent or provider credentials. The automated interval from landing
  navigation to visible holdout results was 1,571 ms, excluding browser setup.
  This does not measure human completion time.
- Backend 55/55, frontend units 12/12, production Chrome 27/27 in 33.3 s.
  TypeScript, ESLint, Ruff, production build and Git whitespace passed.
  Security regressions passed, including legacy isolation, request limits,
  consent, no-store, CSP, sanitized errors and proxy controls. No horizontal
  overflow at eight test widths. Axe reported no violations in the 12 scanned
  states. Desktop and mobile evaluation captures were inspected locally.
  Phase 5 remains pending.

## Phases 4B–4D · 30 December 2026

Started clean at `fd71966`, matching origin. Phase 4A approved. No deployment.

- **4B.** The [development benchmark](EVALUATION_AND_RESEARCH.md#23-development-benchmark--30-december-2026)
  records extraction, evidence, fallback and timing results. Rules recovered
  78/79 labels after corrections, up from 67. A new numeric print-order test
  initially missed a conflict. Narrowing the print directive to physical orders
  fixed it. A fresh rules run reproduced both cohorts' counts, rates and modes.
  Stopped live testing after six attempts on HTTP 429. Zero accepted AI outputs.
- **4C.** The [short study](EVALUATION_AND_RESEARCH.md#4-short-usability-study--ready-to-share)
  is ready for 5–8 volunteers. No observations, ratings or time savings yet.
- **4D.** Baseline inspection found weak workflow contrast, review actions
  buried below mobile checklists, minimal conflict context and flat print text.
  Added local serif and sans typography, a document mark, interactive evidence
  example, one-click rules run, linked steps, question context and brief preview.
  Follow-up reviews fixed wrapping actions, a crowded phone toolbar and low
  loading contrast. Ignored captures in `frontend/tests/artifacts/{before,pass1,final}`
  include desktop and phone states. Inspected actual A4 rendering and extracted
  text, including checked and unchecked tasks, edits and unapproved answer omission.
- Backend 49/49, frontend units 12/12, Chrome integration 26/26 in 31.3 s.
  Ruff, TypeScript, ESLint, production webpack build and Git whitespace passed.
  Existing security checks covered isolated legacy routes, limits, consent,
  sanitized failures, proxy policy, nonces, no-store and stateless review.
  No dependency, telemetry or public API changes.
- Playwright used one worker on local production Next.js and isolated FastAPI.
  No page overflow at 320, 375, 390, 768, 820, 1024, 1440 or 1920 px.
  Axe reported no violations in six states each at 1440×960 and 390×844.
  Unthrottled Chrome first contentful paint for home, workspace and evaluation
  was 76/80/80 ms desktop and 84/92/72 ms phone viewport, one navigation each,
  reduced motion enabled. These local samples are not field measurements,
  independent usability research or accessibility certification.

## Historical verification

## Phase 4A · Security and privacy · 30 December 2026

Started from clean `f9ffe19`. A fetch confirmed zero commits ahead or behind.
Phase 3 approved. Only application-level security changes were verified.
See [API controls](API_CONTRACT.md#production-controls) for settings and limits.

- High risk. Five legacy session and analysis operations had no ownership
  boundary. All returned 404 over loopback HTTP and were absent from public
  OpenAPI. Database initialization and application telemetry setup are off
  on the public path. Development-only legacy code remains isolated.
- High risk. Unbounded input, unrestricted opt-in concurrency and missing request
  quotas could consume memory or paid capacity. Verified body limits, bounded
  peer tracking, clock-based recovery, spoofed forwarding header handling,
  simultaneous mocked calls, slot release and safe retry responses.
- High risk. Previous instrumentation and exception paths could include client
  or provider text. Checked sanitized failures, no persistence in the public
  startup path, no provider without consent and duplicate consent rejection.
  Provider tests used mocks only. No live Groq calls during Phase 4A.
- Medium risk. Wildcard CORS, missing browser policies and unrestricted proxy
  response forwarding were corrected. Verified page-specific script nonces,
  security and no-store headers, inert markup, empty client storage after
  review, trusted destination selection and sanitized timeout/error behavior.
- Backend unittest discovery passed 45/45. Frontend unit tests passed 12/12.
  Chrome on production Next.js and isolated loopback FastAPI passed 17/17 in
  20.1 seconds, including answer review and PDF export. TypeScript, ESLint,
  repository Ruff, production build and Git whitespace checks passed. Existing
  test literals and imports were normalized for Ruff. The build required
  subprocess output and loopback access outside the restricted sandbox.
- `uv audit --frozen` checked 86 packages and reported zero vulnerabilities
  and zero adverse statuses. `npm audit` reported 560 dependencies with zero
  findings across all severity levels. Both audits completed with network
  access after initial sandbox failures. No dependency or lockfile changes.
  Path and credential-pattern checks found no matches. All 26 ignore and
  tracking probes passed. These checks are limited to known patterns and
  current advisory coverage.

## Phase 3 · End-to-end integration · 30 December 2026

Phase 2 approved at `19e369b`. Phase 3 is ready for review. Phase 4 has not started.

- The Next.js POST handler forwards JSON only to FastAPI's stateless v2 endpoint.
  The server-only `BRIEFREADY_API_ORIGIN` defaults to `http://127.0.0.1:8000`.
  Example buttons populate the input. Prepared responses live in tests only.
  Cancellation stops the browser waiting and ignores late results. A provider
  request already sent may still complete.
- Answers are analyzed as separate requests with fresh, unchecked consent.
  Reviewers must choose a scope and approve the wording. Human decisions carry
  null evidence fields. Original quotes remain selectable after resolution.
  Manual draft text stays intact until the user confirms a rebuild.
- Live Groq verification used three synthetic attempts through the v2 FastAPI
  handler. The sandbox attempt stalled and was interrupted. A provider HTTP
  400 returned a usable rules fallback. After selecting native JSON schema for
  the configured GPT-OSS family, the final check returned HTTP 200 with
  `ai_assisted` and one validated requirement. No further provider calls.
  This checks connectivity and mapping only. Accuracy remains unmeasured.
- Isolated backend unittest discovery passed 36/36. Ruff passed on changed
  Python files. Frontend type checking, ESLint, 8/8 unit tests, production
  build and Git whitespace checks passed. The build and loopback browser
  tests ran outside the restricted sandbox after subprocess and socket errors.
- The first Chrome run exposed two incorrect test assumptions about question
  order and alert selection. After correction, 12/12 workflow tests passed
  before print support was added. Final suite passed 14/14 in 15.6 seconds
  against production Next.js and isolated Uvicorn with no DB or Groq key.
  Coverage included widths 320, 390, 820 and 1440, Unicode, consent, failures,
  cancellation, conflicts, exclusions, conditional scope, answer approval,
  clipboard denial and manual edits. Chrome generated a PDF in memory. Print
  media showed the edited text and task state without private answer notes.
  The native OS save dialog was not automated. Screenshots are ignored under
  `frontend/test-results/` and replaced on each browser run.
- For local rules-only startup from the repository root, run
  `DATABASE_URL='' GROQ_API_KEY='' LANGSMITH_TRACING=false LANGSMITH_API_KEY='' LOGFIRE_TOKEN='' LOGFIRE_SEND_TO_LOGFIRE=false DEBUG=false APP_ENV=test .venv/bin/python -m uvicorn api.main:app --host 127.0.0.1 --port 8000`.
  In a second terminal run `cd frontend && npm run dev`. For the automated
  browser suite run `npm run build && npm run test:e2e` in `frontend/`.
- Public deployment remains blocked by legacy session access, persistence and
  content telemetry risks. No public exposure or evaluation was performed.

## Phase 2 · Evidence-grounded analysis · 30 December 2026

Phase 1 and hygiene approved. Fetched origin before editing and verified the clean
branch matched its upstream. Phase 2 is ready for review. Phase 3 has not started.

- Backend `.venv/bin/python -B -m unittest discover -s tests` passed 35/35
  (13 existing and 22 new). Ruff passed on changed Python files. Frontend
  `npm test` passed 7/7. No frontend changes.
- Local Uvicorn over loopback with no database, AI key or external tracing
  returned 200 for health, OpenAPI and all eight categories. Six synthetic
  v2 responses returned 200, preserved the original text and passed canonical
  validation. Cases covered a website, Android delivery app, logo with budget
  and date, excluded authentication with conditional analytics, conflicting
  deadlines and a café menu with consent but no key. The last used
  `rules_fallback`. Invalid string consent returned 422. Legacy analysis
  without a database returned 503.
- The shared graph ran with a mocked model. Timeout, malformed output, unsupported
  claims and absent credentials were tested without live provider calls.
  Live provider behavior, extraction accuracy and professional evaluation remain
  unverified. See [API limits](API_CONTRACT.md#processing-sequence-and-verification-boundary).
- Block public deployment until legacy session access, raw persistence and content
  telemetry are isolated or secured. Public hardening remains in Phase 4.

## Phase 1 · Engineering and repository hygiene · 30 December 2026

At this checkpoint technical approval had been received and visual review was pending.

- Added permanent contributor standards and corrected ignore rules. Git checks
  confirmed 30 private or generated paths were excluded and 20 required paths
  stayed trackable, including frontend environment examples. No tracked files
  matched the ignore rules.
- A pattern scan of 89 tracked and candidate files found no apparent credentials.
  Manual fixture review found synthetic requests only. Emoji occurrences were
  legitimate Unicode examples or tests and were retained.
- TypeScript, ESLint, production build and Git whitespace checks passed.
  Frontend unit tests passed 7/7, Chrome regression tests 8/8 and backend tests 13/13.

## Phase 1 · Frontend foundation · 30 December 2026

Implementation complete for review. No Phase 2 execution, deployment or live analysis.
From `frontend/` use Node 22.24.0 and npm 10.9.9. Run `npm ci` on a fresh checkout,
then `npm run dev` for http://127.0.0.1:3000. The production check uses
`npm run build` followed by `npm run test:e2e` with installed Chrome on a temporary loopback server.

- Next.js App Router, React, TypeScript, Tailwind, Lucide, local Geist and Instrument Serif
  fonts, and shadcn/ui New York button, checkbox and tabs. Zod validates the
  canonical contract. The typed v2 client is isolated from preview mode.
- `npm run typecheck`, `npm run lint` and the production build passed. The sandbox
  blocked npm downloads, build subprocess output and loopback testing. Approved
  runs succeeded. npm flagged ESLint 9 as deprecated.
- `npm test` passed 7/7. All three synthetic fixtures separately validated against
  Python CanonicalAnalysisResponse. Existing Python regression tests passed 13/13.
- Playwright passed 8/8 after correcting a scope selector to use its combobox role.
  Chrome screenshots in ignored `frontend/test-results/` cover 320, 390, 820 and
  1440 CSS pixels. Tests exercised Unicode highlighting via keyboard, editing,
  rejection, conflict resolution, checklists, independent clipboard actions,
  copy denial, draft preservation and custom input without API calls.
- Examples show prewritten results. Custom requests support local manual review.
  Edits and answer notes are in memory only. No answer reanalysis, public deployment,
  PDF export, professional outcomes or extraction metrics are claimed.

## Phase 0.1 · Team specification reconciliation · 30 December 2026

**Phase 0 is complete. Phase 0.1 was approved. Phase 1 was subsequently authorized at `426a123`.** This
documentation review is separate from preflight task 0.1. The team-supplied
rubric reserves 15 points for three new Round 3 proposals. Original commitments
remain Round 2 deliverables. See [the scope](MASTER_PLAN.md) and
[manual clarification contract](API_CONTRACT.md).

The two historical root files `objective.md` and `Round2_selection.md` were absent
from the checkout and local Git history. Current Markdown links were checked
against local files. The Phase 0 results below are historical. They do not measure
extraction accuracy or professional outcomes. No evaluation results or interviews
were added in this review.

## Phase 0 reproduction and results

- Shell Python 3.14.4, uv 0.12.9. Existing Python 3.14 pin retained.
  `uv sync --frozen` used existing CPython 3.14.7, created ignored .venv, built
  the local project and installed 85 packages after cache access was granted.
  `uv lock --check --offline --no-cache --no-python-downloads` resolved 87 packages.
  No changes to manifest or lock.
- `.venv/bin/python -B -m unittest discover -s tests -v` passed 13/13.
  Coverage includes blank and oversized messages, exact source, request fields,
  strict consent, settings rejection of zero maximum pool size, v1 compatibility,
  no graph without consent, canonical JSON round trip, documented examples,
  emoji and CRLF spans, missing and human provenance, checklist eligibility,
  unresolved conflicts, question order and conservative adapter behavior.
- For isolated runtime checks, explicitly override DATABASE_URL, GROQ_API_KEY,
  LANGSMITH_API_KEY and LOGFIRE_TOKEN with empty strings. Set LANGSMITH_TRACING
  and LOGFIRE_SEND_TO_LOGFIRE to false. Do not rely on local .env defaults.
  Run `.venv/bin/python -m uvicorn api.main:app --host 127.0.0.1 --port 8000`
  under those overrides. The audit used an ephemeral loopback port instead.
- FastAPI import and async ASGI lifespan passed. The synchronous TestClient
  attempt stalled and was interrupted. The sandbox denied socket creation,
  then an approved loopback Uvicorn check succeeded. Startup skipped DB setup,
  app.state.db_engine was None and shutdown completed.
- Both ASGI and Uvicorn returned HTTP 200 for /health (ok), /openapi.json
  (five paths, consent default false) and /api/v1/categories/ (eight categories).
  Uvicorn returned 503 for POST /api/v1/analyze without a DB.
- Separate async ASGI checks with the DB dependency stubbed returned 409 for
  omitted and false consent, 422 for string consent and blank input. Graph
  construction was never called. Production database and paid AI were not used.
- `git diff --check` passed. No commits, pushes, merges or deployment.

## Release blockers

Keep private development routes isolated. Session ownership, legacy persistence
and content instrumentation remain unsafe for public access. Before release
verify TLS, origin restrictions, IP and cost limits across instances, request
buffering limits, cache bypass and platform logging controls in the selected
hosting environment. Current counters apply within one backend worker.
External provider handling is governed by provider terms. Prompt screening
is heuristic. Model accuracy and research outcomes remain unmeasured.

## Historical record · 29 December 2026

Vansh Sharma’s backend snapshot covered branch `agent` at `1677447` plus
then-uncommitted database, LangSmith and session changes. The database work
landed in `17a993b` and was merged into main by `1883d2d`. These are prior
team observations, separate from the isolated Phase 0 checks above.

### Runtime and database at that time

- [x] `pyproject.toml`, `uv.lock`, `.env.example`, and `Makefile` (`dev` and `start` targets using `uvicorn api.main:app`) are in place, including `psycopg[binary,pool]` (`3.3.11` / `3.3.4`) and `sqlalchemy[asyncio]` (`2.1.10`).
- [x] Settings loaded via Pydantic Settings in `src/config/settings.py`: app metadata, `GROQ_*`, `LOGFIRE_*`, `LANGSMITH_*` (`TRACING`, `API_KEY`, `PROJECT`, `ENDPOINT`), and Postgres settings (`DATABASE_URL`, `DB_POOL_MIN_SIZE`, `DB_POOL_MAX_SIZE`, `DB_CONNECT_TIMEOUT`, `DB_SSLMODE`). `NEON_API_KEY` is intentionally omitted because Neon SQL connections only require `DATABASE_URL`.
- [x] Logfire setup in `src/core/logger.py`; LangSmith initializer in `src/core/langsmith.py` (`configure_langsmith`, `get_langsmith_client`); FastAPI startup/shutdown lifecycle in `src/core/startup.py` wiring Logfire, logger, LangSmith, and Neon PostgreSQL.

- [x] `src/services/database/postgres.py` provides SQLAlchemy 2.0 Async `Base`, URL normalization (`postgresql://` / `postgres://` → `postgresql+psycopg://`), `init_database()` (runs `SELECT 1` and `Base.metadata.create_all`; skips gracefully when `DATABASE_URL` is empty), `close_database()`, `get_db_session()` FastAPI dependency (rolls back on error; HTTP `503` if uninitialized), `get_db_engine()`, `get_session_factory()`, and `check_database_health()`.
- [x] `api/schemas/tables/analysis_table.py` defines `AnalysisTable(Base)` (`__tablename__ = "analysis"`) with UUID `id` (`String(64)` PK), `session_name`, nullable `JSONB` columns (`user_message`, `project_summary`, `requirements`, `clarification_questions`), `created_at`, and `updated_at`.

FastAPI used lifespan hooks, CORS, a global Logfire exception handler and router
mounting. `AgentState` held category, chat history, parallel outputs and final
`AgentOutput`. The project, requirements and question prompts used
`ChatPromptTemplate` with optional history. Graph compilation attempted Mermaid
PNG rendering with error handling. The [API contract](API_CONTRACT.md) records
the route inventory and corrects the earlier temperature-zero and deterministic
short-ID descriptions.

### Reported checks

- [x] `ruff check .` passed with `0` errors (`All checks passed!`).
- [x] Verified OpenAPI paths: `['/api/v1/analyze', '/api/v1/categories/', '/api/v1/sessions/', '/api/v1/sessions/{session_id}', '/health']`.
- [x] **Live NeonDB check:** `init_database()` connected directly via `DATABASE_URL` (`CONNECTED: True`), created the `analysis` table automatically, `check_database_health()` returned `HEALTHY: True`, and `close_database()` closed cleanly.
- [x] Verified `configure_langsmith()` disabled/enabled behavior and startup hook integration (`app.state.langsmith_enabled`).
- [x] Verified mocked async session CRUD (`create_session`, `get_all_sessions`, `get_session`, `update_session`), analysis DB persistence (create, update existing `session_id`, `404` on unknown `session_id`), parallel graph execution, `schema_without_id` binding, and `A`/`R`/`U`/`Q` ID generation.
- [x] Verified `graph.png` exists at the repository root.

> **Note:** Graph inference checks above used **mocked LLM responses**. Live Groq inference, remote LangSmith trace ingestion, and Logfire cloud export have not yet been verified end to end.

### Outstanding work at that time

The planning documents existed but the root README lacked setup instructions.
Tests and evals contained only package markers. Evidence verification, conflict
detection, fallback, rate limiting, review and export, frontend, labelled data,
interviews, deployment and submission were pending. The earlier backlog proposed
pytest, a session-based workspace and separate v1 actions. The current plan uses
unittest and stateless public analysis. For future persisted schema changes,
the team proposed Alembic migrations beyond startup table creation.
