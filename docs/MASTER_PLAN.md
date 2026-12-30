# BriefReady · HackTheFuture Round 2

Team Next Big Thing. Deadline **31 December 2026, 10:00 AM IST**.
Siddharth Singh leads software development and AI engineering. Vansh Sharma owns AI/ML
development. Ownership below is a work allocation, not an attribution of completed work.

| Judging criterion | Points |
|---|---:|
| Core workflow | 30 |
| Technical depth and reliability | 25 |
| Progress against original plan | 20 |
| Three meaningful new improvements proposed for Round 3 | 15 |
| Usability | 10 |
| Total | 100 |

P0 denotes a release blocker. P1 covers enhancements and research that must not delay paste-to-copy.
Verification is recorded in [PROGRESS](PROGRESS.md). **Phases 0 through 4A are approved. Phases 4B–4E were reviewed. The authorized local competition sprint supersedes the earlier freeze. External release is pending. Human testing is pending. Phase 5 preparation is approved. Git publication awaits review.**
Use [API_CONTRACT](API_CONTRACT.md) for integration and [the research plan](EVALUATION_AND_RESEARCH.md)
for evaluation. A plan or mock does not demonstrate a working release.

## Scope and scoring

The three **original proposal commitments** belong to Round 2 delivery and progress
against the original plan. Deliver exact quote highlighting, prioritized questions
with conflict detection, and an editable copy-ready brief with an accessible checklist.

The rubric names three improvements for **15 points**. To cover both interpretations, demonstrate the three commitments above and separately present these three Round 3 proposals.
Describe their value in the submission and defer their implementation.

1. Secure client approvals would remove manual re-entry. Use revocable, expiring invitations scoped to specific questions and a separate approval record. Acceptance requires every expired, revoked or out-of-scope invitation in the test matrix to be denied and zero changes to approved scope without explicit review.
2. Brief history would reveal changes to deliverables, price and timing. Add opt-in storage for access-controlled, immutable snapshots with stable evidence references. In a labelled edit sequence, identify every addition, deletion and modification, restore the original snapshot exactly and preserve its original citations.
3. Today the checklist records completion without testable sign-off. A readiness assessment would show remaining blockers and missing approved checks. Propose Given/When/Then checks linked to confirmed requirement IDs. Require human approval before export. Every exported criterion must resolve to a current confirmed item and every changed or rejected parent must invalidate its previous approval.

These proposals require separate design and privacy review. Round 2 already supports manual clarification and keeps review state in memory.

Support all [eight project categories](PROJECT_OVERVIEW.md). Ask only relevant
questions, such as campaign channels for marketing work, without assuming a website.
Keep the existing FastAPI and LangGraph orchestration. Add no autonomous agents.
The public workflow must be stateless and login-free, run without a database or
AI credentials, and require per-request consent for external AI.

## Phase 0 · Runtime stabilization and API contract

| ID | Priority | Owner | Depends on | Acceptance |
|---|---|---|---|---|
| 0.1 | P0 | Both | — | Confirm clean feature branch and compare with 1883d2d |
| 0.2 | P0 | Siddharth | 0.1 | Contributor guide, plan, progress and contract linked |
| 0.3 | P0 | Vansh | 0.1 | Frozen sync, import, local startup, health, schema, categories and config checked |
| 0.4 | P0 | Both | 0.3 | Versioned request and response models, migration and candidate mapping defined |
| 0.5 | P0 | Both | 0.4 | Stateless processing stages and release safeguards specified |
| 0.6 | P0 | Both | 0.4 | Reproducible input, consent, response, evidence and compatibility tests |

## Phase 1 · Frontend foundation

Tasks 1.1 and 1.2 passed local verification against synthetic examples and manual input. See [verification results](PROGRESS.md). Live analysis remains in Phases 2–3.

| ID | Priority | Owner | Depends on | Acceptance |
|---|---|---|---|---|
| 1.1 | P0 | Siddharth | 0.6 | Next.js, React, TypeScript and Tailwind application builds with exactly three routes defined below |
| 1.2 | P0 | Siddharth | 1.1, 0.4 | Accessible paste, example, reset, privacy warning, unchecked consent and typed synthetic fixture |

| Route | Purpose |
|---|---|
| `/` | Concise landing page with a direct path to the workspace |
| `/workspace` | Paste, analyze, see summary counts, review source and conflicts, clarify, edit and copy |
| `/evaluation` | Methodology, actual test results, research findings, shortfalls and limitations. Label pending measurements explicitly. |

## Phase 2 · Evidence-grounded analysis engine

Siddharth implemented this phase on the feature branch with no parallel backend work.
The table preserves the original ownership plan. The stateless endpoint uses local
rules and optional review through the shared LangGraph requirements branch.
Local checks cover the provider boundary with mocks. See the [development benchmark](EVALUATION_AND_RESEARCH.md) for measured accuracy.

| ID | Priority | Owner | Depends on | Acceptance |
|---|---|---|---|---|
| 2.1 | P0 | Vansh | 0.5, 0.6 | Stateless rules extract explicit items, vague phrases and gaps without a key or DB |
| 2.2 | P0 | Vansh | 2.1 | Consented graph only, bounded failures fall back to rules, unsupported claims rejected |
| 2.3 | P0 | Both | 2.2 | Negations, conditions and conflicts safe, questions ranked, brief and checklist grounded, v2 route tested |

## Phase 3 · Frontend-backend integration

The workspace submits original messages and individual client answers through
the same-origin v2 route. Each submission needs its own consent for Groq.
The reviewer chooses the agreed scope before an answer changes the brief.
Source quotes and later human decisions remain separate in memory. Edited
drafts can be compared with the updated text before rebuilding or printing.

Local verification passed 36 backend tests, 8 frontend unit tests and 14 Chrome
integration tests. One live synthetic check returned validated AI-assisted
output. See [verification details](PROGRESS.md) for coverage and limitations.

| ID | Priority | Owner | Depends on | Acceptance |
|---|---|---|---|---|
| 3.1 | P0 | Siddharth | 1.2, 2.3 | Real analysis, mode, retries, original text and exact Unicode highlights work |
| 3.2 | P0 | Both | 3.1 | Review, conflict questions, editable brief, checklist and independent copy actions work |
| 3.3 | P0 | Both | 3.2 | Manually enter client answers, rerun analysis and review human decisions separately without changing original quotes or offsets |
| 3.4 | P1 | Siddharth | 3.2 | Print-friendly edited brief and checklist support browser Save as PDF after paste-to-copy works. No release dependency. |

## Phase 4 · Security, testing and evaluation

Phase 4A covers task 4.1 and its security regressions. Default startup isolates
legacy routes and database initialization. See the [public inventory](API_CONTRACT.md#backend-route-inventory)
and [production controls](API_CONTRACT.md#production-controls). Public release
requires verified ingress isolation, shared abuse controls and logging policies.
Phase 4B measured 20 labelled development scenarios. Phase 4C prepared the
counterbalanced study. Participation and interview findings remain pending.
Phase 4D added the interactive example, evidence review and document redesign.
Phase 4E covers review diagnostics, prioritized questions and a frozen synthetic holdout. The first holdout missed the recall and unsupported-confirmation targets.
The release correction addressed automatic checklist eligibility and clause
boundaries. The rerun is a regression on previously inspected examples.
The final local sprint extends qualifier and revision handling, keeps disputed counts out of required work, gives conflicts first priority and gates sharing on revision approval. Preserve the new lock’s first-run failures alongside inspected replays. Optional external evaluation requires separate authorization. Local feature work is now frozen for review. See the [verification log](PROGRESS.md) for local checks and limitations.

| ID | Priority | Owner | Depends on | Acceptance |
|---|---|---|---|---|
| 4.1 | P0 | Vansh | 2.3 | Public surface excludes unsafe sessions and legacy persistence, content logs off, rate limits, debug off, restricted origins |
| 4.2 | P0 | Both | 3.3, 4.1 | Twelve audit scenarios, keyboard and mobile checks run, failures documented |
| 4.3 | P1 | Both | 4.2 | Label 12–20 requests and report explicit requirement recall, exact quote and offset accuracy and unsupported confirmed count |
| 4.4 | P1 | Siddharth | 3.2 | Seek 5–8 consenting professionals where feasible and report actual interviews, manual versus assisted brief times and shortfalls |

Task 4.3 completed the [semantic review](EVALUATION_AND_RESEARCH.md#deepeval-semantic-review--30-december-2026). Twelve custom G-Eval batches met 0.80 across all eight categories. Identical paired drafts showed no AI gain. Keep semantic judgments separate from deterministic Evidence Gate checks and independent evaluation.

## Phase 5 · Deployment

| ID | Priority | Owner | Depends on | Acceptance |
|---|---|---|---|---|
| 5.1 | P0 | Both | 4.2, deployment approval | Public fresh-browser paste-to-copy test works without login, DB, permanent storage or AI key |

## Phase 6 · Documentation and submission

| ID | Priority | Owner | Depends on | Acceptance |
|---|---|---|---|---|
| 6.1 | P0 | Siddharth | 5.1 | README, live link, setup, environment and run instructions, disclosures, actual evaluation status, limitations and three distinct Round 3 proposals with expected user benefit reviewed |
| 6.2 | P0 | Both | 6.1, submission approval | Check official instructions, proposal/report materials and receipt, target 9 AM IST with one hour reserved |

## Implementation and acceptance criteria

Keep the GitHub repository layout. Use `frontend/app/` for the three routes,
`frontend/components/` for workspace, analysis, evidence, questions and brief
controls, and `frontend/lib/` and `frontend/types/` for shared logic and types.
Use Tailwind with consistent components such as shadcn/ui. Keep Python routes,
schemas and mapping in `api/`, graph code in `src/agents/`, and reusable extraction,
validation, question and brief logic in `src/services/`.

### Technical Pipeline (Grounded by Design)

```mermaid
flowchart TD
    FE["Next.js + TypeScript<br/>Input, Review, Brief Editor, Evaluation UI"] --> API["FastAPI + Python<br/>Validation & Orchestration"]
    API --> RB["Rule-based Extraction<br/>Vague terms, categories & fallback"]
    RB -->|Explicit consent and key available| LLM["Existing LangGraph and Groq<br/>Structured candidates"]
    RB --> VAL["Pydantic Validation<br/>Schema & status enforcement"]
    LLM --> VAL
    VAL --> EG["Evidence Gate<br/>Exact quotes, offsets & conflict checks"]
    EG --> BC["Brief Composer<br/>Confirmed items & unresolved fields"]
    BC --> OUT["Editable brief, checklist and copyable questions"]
```

### Module A — Request Workspace

| ID | Requirement | Priority |
| --- | --- | --- |
| A01 | Paste long, multi-paragraph client requests | P0 |
| A02 | Support all project categories (optional selector + “Other” / automatic) | P0 |
| A03 | Input validation (empty, unusable, length limits) | P0 |
| A04 | Helpful example request templates | P0 |
| A05 | Clear and reset input | P0 |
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
| B06 | Consistent classification: `confirmed` / `unclear` / `missing` with a separate `conflicts` collection linking unresolved `unclear` items | P0 |
| B07 | Ambiguous phrase detection (e.g., “modern”, “simple”, “attractive”, “ASAP”) | P0 |
| B08 | Context-aware missing information detection (no forced website-only fields) | P0 |
| B09 | Contradiction / conflict detection with explanation | P0 |
| B10 | Requirement / question priority assignment | P0 |
| B11 | Evidence-grounded output (exact quote + offsets) | P0 |
| B12 | Deterministic rule-based fallback on model failure or invalid output | P0 |

### Module C — Evidence & Review Interface

- Show original request alongside extracted requirements.
- Display exact source quotes for source-backed confirmed and unclear requirements.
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
- In Phase 3 accept answers separately, rerun analysis and review human decisions without changing original source evidence or offsets.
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

**Revision safety.** Preserve the original message and quotations. Show superseding quantities, prices and dates as proposed alternatives until approved. Never infer a final choice. Keep private answer notes apart from approved wording. Recheck attached tasks and edited text on each change. Require explicit review of the latest draft after a manual edit becomes stale. Literal removal checks cannot validate arbitrary prose.

**Exports:** Copying the brief and questions is P0. A print-friendly view for browser Save as PDF is P1 and must never delay paste-to-copy. Never present missing information as agreed scope.

### Module F — Evaluation and research

Show dataset size, category coverage, actual measurements, human review,
participant roles, findings, implemented feedback and limitations. Follow the
[research methodology](EVALUATION_AND_RESEARCH.md) for scoring and reporting.
Keep the reproducible runner and labelled cases in `evals/`. Use `research/` for
anonymized study materials such as the interview guide, notes template and report.

### Security and release checks

- Keep client messages out of permanent storage and logs. Keep provider keys
  server-side in environment variables. Exclude local environment files, caches,
  build outputs and private interview recordings or notes from Git.
- Rate-limit analysis, test prompt injection, and cover API routes, DB sessions,
  graph nodes, semantic checks and fallback with the existing unittest suite in
  `tests/`. Verify the full paste-to-copy flow with Playwright.
- Test the public frontend and API in a fresh browser. Use Vercel and Render from the same approved `main` revision.
  Follow the [deployment handoff](API_CONTRACT.md#production-handoff). Require validated evidence for confirmed source claims, clear
  unresolved items and documented research limitations before submission.
