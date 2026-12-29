# BriefReady — Status & Progress

**Last checked:** 29 December 2026  
**Submission deadline in the planning documents:** 31 December 2026, 10:00 AM IST (confirm against the official hackathon instructions).  
**Overall status:** Planning documentation is present. Product implementation, evaluation, interviews, and deployment are still pending.

> This tracker describes the repository state checked on the date above. A planned task is not complete until its implementation or result exists and has been verified.

## Snapshot

| Workstream | Current state | Completed | Still needed |
| --- | --- | --- | --- |
| Product scope and planning | Source plans and project docs are present | Scope, user journey, requirements, architecture and evaluation plan documented | Keep docs aligned with implementation |
| Repository foundation | Minimal Python `uv` scaffold | `pyproject.toml`, `uv.lock`, `.python-version`, `src/brid/__init__.py` exist | Decide final layout; initialize meaningful app structure; first commit and remote |
| Backend and analysis | Not implemented | None verified | FastAPI, schemas, extraction, Evidence Gate, fallback, routes and error handling |
| Frontend | Not implemented | None verified | Next.js app, workspace, review, questions, brief and evaluation views |
| Evaluation | Plan documented only | Metrics and dataset plan defined | Labelled dataset, runner, human review and actual results |
| User research | Plan documented only | Interview guide/questions are in planning docs | Recruit and interview 5–8 professionals; anonymize notes and report findings |
| Deployment and submission | Not started | None verified | Deploy, test public flow, prepare final materials and submit |

## Verified completed work

- [x] `objective.md` contains the Round 2 master build plan.
- [x] `Round2_selection.md` contains the planning conversation and selection material.
- [x] `docs/README.md` provides a navigation guide.
- [x] `docs/PROJECT_OVERVIEW.md` explains what BriefReady is, why it is being built, and its scope.
- [x] `docs/BUILD_SPEC.md` records the intended architecture, modules, API shape and product requirements.
- [x] `docs/EVALUATION_AND_RESEARCH.md` records the evaluation and interview plans.
- [x] A minimal Python package scaffold exists at `src/brid/__init__.py`; it currently only prints `Hello from brid!`.
- [x] `pyproject.toml` and `uv.lock` are present.

These checked boxes mean the material or scaffold exists; they do not mean the product features described in it have been implemented.

## Repository state observed

- The repository has no Git commits yet; the files are currently uncommitted/untracked.
- There is no `frontend/`, `backend/`, or `research/` implementation tree in the current file list.
- The root `README.md` is empty.
- `a.py` and `brain.md` are present; their final role in the project has not been decided.
- The Python package metadata currently describes a generic `brid` scaffold and lists `pandoc` and `pypandoc`; FastAPI and application schemas are not present.
- No implementation, test, evaluation, interview, or deployment result was found in the files checked for this tracker.

## Remaining work

### 1. Repository and foundation

- [ ] Decide and create the final repo structure for the frontend, backend, research assets and docs.
- [ ] Decide whether to retain, move or remove the scratch files `a.py` and `brain.md`.
- [ ] Add a useful root `README.md` with setup and run instructions.
- [ ] Add safe environment configuration guidance and `.env.example` once provider/config choices are known; never commit secrets.
- [ ] Create the initial Git commit and connect the intended GitHub remote.
- [ ] Choose an LLM provider, or define the no-provider fallback path.

### 2. Backend and core product

- [ ] Build the FastAPI app and Pydantic request/response schemas.
- [ ] Implement generic project requirement analysis: confirmed, unclear, contextually missing and conflicting information.
- [ ] Implement the Evidence Gate: exact source quote and offset checks, with conservative handling of unsupported claims.
- [ ] Implement deterministic fallback behavior for unavailable or invalid model output.
- [ ] Implement health, analysis, requirement review, clarification-question, brief generation and PDF export routes as needed by the MVP.
- [ ] Handle validation, privacy, rate limiting and model/API errors safely.
- [ ] Add and run backend tests for the core behavior.

### 3. Frontend

- [ ] Build the request workspace with category selection, input validation and loading/error states.
- [ ] Show analysis results alongside original text and verified evidence highlighting.
- [ ] Add review actions for editing, confirming, rejecting and adding requirements.
- [ ] Build prioritized clarification questions and the manual answer/re-analysis loop.
- [ ] Build the editable project brief and copy/PDF export.
- [ ] Build the evaluation/research view using actual results only.
- [ ] Add and run end-to-end checks for the main user flow.

### 4. Evaluation and research

- [ ] Create 30–50 labelled project requests across the agreed generic project categories; clearly mark synthetic examples and anonymize permitted real examples.
- [ ] Define the scoring rubric and implement a reproducible evaluation runner.
- [ ] Measure precision, recall, F1, evidence accuracy, unsupported-confirmed rate, ambiguity/question quality and latency where supported.
- [ ] Record dataset version, run date, configuration, outputs, reviewer method and limitations.
- [ ] Recruit and interview 5–8 relevant professionals with consent-aware note/recording practices.
- [ ] Anonymize findings, summarize themes and record product changes based on feedback.

### 5. Deployment and submission

- [ ] Deploy frontend and backend to public judge-accessible URLs.
- [ ] Run a fresh-browser smoke test against the public app and resolve issues.
- [ ] Update documentation with implemented routes, setup, test results, real evaluation numbers and research findings.
- [ ] Prepare the required Round 2 proposal/report materials and verify official submission instructions.
- [ ] Submit before the official deadline.

## Round 2 completion bar

The project is ready only when the core request-to-brief flow works end to end, confirmed requirements have validated evidence, unresolved items are clearly presented, the evaluation and research claims are backed by actual work, and the deployed public app has been checked. The full intended scope is in [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) and [BUILD_SPEC.md](BUILD_SPEC.md).

## Future work (not Round 2 completion claims)

The planning documents reserve these as possible Round 3 improvements:

1. A client-facing clarification loop that collects answers and updates briefs.
2. Brief version history and scope-change tracking.
3. More advanced acceptance criteria and project-readiness assessment.
