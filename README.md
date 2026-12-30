# BriefReady

*Clarity before commitment.* Team Next Big Thing · HackTheFuture Round 2

BriefReady turns a client message into an editable project brief.
Review the original words behind each requirement, resolve open questions
and copy the agreed scope.

## Judge walkthrough

[Round 2 source branch](https://github.com/VashuTheGreat/BriefReady/tree/main) · [Official problem](https://docs.google.com/document/d/1eaj1BcBkqxv03VBtTcBCkiPiOsy82leh/edit) · [Submitted proposal](https://drive.google.com/file/d/1UPru4ezdf_rfIkqK6oNkQdWPO1RPN3ig/view)

PR #4 merged into `main` at `b690c05`. Hosting requires the subsequent [Phase 5 configuration](docs/API_CONTRACT.md#production-handoff). No public deployment is verified.

1. Start the services below. Open [the live local example](http://127.0.0.1:3000/workspace?example=mobile&run=1) or paste your own synthetic request. Leave AI off.
2. Select live order tracking. Check the highlighted source. Compare both deadlines in Resolve conflict, then cancel to keep them open.
3. Open Questions and enter “Deliver within 21 days.” for the deadline. Analyze, review and confirm the agreed required scope. Check the original evidence and human decision.
4. Check a deliverable, edit the brief title, preview and approve. Copy or print to PDF. Changing a decision invalidates approval. Compare or rebuild a manual draft before sharing. Reload clears the review.
5. Visit [evaluation](http://127.0.0.1:3000/evaluation) for first-run failures, replays and the limits of the AI comparison.

[DeepEval results](docs/EVALUATION_AND_RESEARCH.md#deepeval-semantic-review--30-december-2026) cover nine inspected synthetic requests. Both modes scored 0.90 for faithfulness, conflict handling and clarification, and 0.80 for completeness on the same three requests. Six further rules cases scored 0.90, 1.00, 0.80 and 0.80 respectively. Each score covers a batch. DeepEval evaluates draft quality after generation. The Evidence Gate checks unsupported confirmations during analysis.

## Running the stateless product

Use Python 3.14 with uv and Node 22 or 24 with npm. From the root run `uv sync --frozen` and `npm ci --prefix frontend` once.

With the frozen Python environment and frontend dependencies installed, start
the API from the repository root. These local checks disable external AI,
database access and tracing even if the checkout has local settings.

```sh
APP_ENV=test ENABLE_LEGACY_ROUTES=false DEBUG=false DATABASE_URL='' GROQ_API_KEY='' \
  LANGSMITH_TRACING=false LANGSMITH_API_KEY='' LOGFIRE_TOKEN='' LOGFIRE_SEND_TO_LOGFIRE=false \
  CORS_ORIGINS='[]' make start
```

Run `cd frontend && npm run dev` in another terminal (pass `-- --port 3000`
or unset `PORT` if root `.env` exported `PORT=8000`) and open
[the workspace](http://127.0.0.1:3000/workspace). Only development defaults to
a loopback API. Production requires server-only `BRIEFREADY_API_ORIGIN` on Vercel and matching `BRIEFREADY_PROXY_SECRET` values on both servers.
See [production controls](docs/API_CONTRACT.md#production-controls) before hosting.

## Implementation and contributions

Siddharth Singh, team lead, reports product planning, frontend architecture and development, backend stabilization, evidence rules, integration, security, testing and evaluation. Seven feature-branch commits through 721a922 support the development history. Vansh Sharma reports initial specification, backend architecture, AI/ML, LangChain, LangGraph, Groq, authentication and database integration. History records Vansh’s initial commit and merges plus early implementation commits by VashuTheGreat. Confirm that account attribution and off-Git planning individually before submission.

The team significantly used AI assistance for planning, implementation across Python and TypeScript, tests, synthetic labels, design review, debugging, documentation and submission preparation. Members should review the final diff and explain their work. The application uses a separate, optional Groq review. See [architecture](docs/MASTER_PLAN.md) and [evaluation](docs/EVALUATION_AND_RESEARCH.md). Public v2 uses FastAPI and Pydantic with one optional LangGraph review node. Legacy authentication, persistence and tracing are outside that workflow. The frontend uses Next.js, React, TypeScript, Tailwind, shadcn/ui-style Radix components, Lucide, Geist and Instrument Serif. Playwright, axe, Python tests and optional DeepEval support evaluation. See the lockfiles for dependencies. Verify third-party licensing, reused templates and any work predating the event with both members before publishing.

## Questions for a live review

**Does highlighting prove a claim is correct?** It proves where the words occur. On the first release lock every span matched, but the engine still accepted competing illustration counts. We now hold both for review. An unfamiliar construction can still be misread.

**Why keep AI optional?** Local analysis works without a provider. The model can flag uncertainty but cannot add mandatory tasks. The three paired checks produced identical drafts with extra latency. We have no evidence of improved recall from AI.

**Can I trust the export after changing a decision?** The shared revision locks again. Compare the current draft and remove stale wording or rebuild, then approve. We cannot detect every paraphrase, revoke a previous clipboard copy or prevent a user from manually transcribing text.

**What do the evaluation numbers establish?** They measure synthetic extraction, exact spans and linked questions. They do not measure client satisfaction, time saved or accuracy on unseen work. All present datasets have now been inspected.

**What leaves the browser?** The same-origin proxy forwards each submitted request to the analysis service. Only explicit consent permits Groq review. Private answer notes stay out of the generated brief unless copied into an approved decision. Public host logging and retention controls still require verification.

## Documentation

| Start here | What to look for |
|---|---|
| [Project overview](docs/PROJECT_OVERVIEW.md) | Users, eight project categories, product journey and round boundaries |
| [Master plan](docs/MASTER_PLAN.md) | Judging rubric, ownership, phases, architecture and acceptance criteria |
| [Progress](docs/PROGRESS.md) | Authorization, verification commands, actual results, blockers and historical checks |
| [API contract](docs/API_CONTRACT.md) | Integration examples, versions, evidence, Unicode offsets, consent and routes |
| [Evaluation and research](docs/EVALUATION_AND_RESEARCH.md) | Dataset, scoring, timing comparison and consent-based interview guide |
| [Contributor guide](AGENTS.md) | Branch safety, phase boundaries and testing practices |

Earlier planning cited `objective.md` (master build document) and
`Round2_selection.md` (planning conversation covering the proposal, judging,
privacy and deadline). Neither historical source is available in this checkout.
