# BriefReady

*Clarity before commitment.* Team Next Big Thing · HackTheFuture Round 2

BriefReady aims to turn a client message into an editable project brief.
Review the original words behind each requirement, resolve open questions
and copy the agreed scope.

## Running the stateless product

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
a loopback API. Production requires a server-only `BRIEFREADY_API_ORIGIN`.
See [production controls](docs/API_CONTRACT.md#production-controls) before hosting.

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
