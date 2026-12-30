# BriefReady contributor guide

Read [the plan](docs/MASTER_PLAN.md), [progress](docs/PROGRESS.md) and
[API contract](docs/API_CONTRACT.md) first. Use the [root index](README.md) for navigation.

Keep scope and acceptance criteria in the master plan, wire changes in the API
contract and dated verification in progress. Keep measured outcomes and
interview findings in [evaluation and research](docs/EVALUATION_AND_RESEARCH.md).
Link to the owning document instead of maintaining parallel trackers.

- Check branch, HEAD, status and diffs before edits. Preserve teammate work and stop on conflicts.
  Use a feature branch. Do not push, merge or deploy without explicit approval.
- Stay in the approved phase. Record verified results and blockers by task ID in PROGRESS.
- Keep FastAPI, Pydantic and the existing LangGraph internals separate from public response mapping.
  Preserve original input and validate evidence before confirming scope.
- Keep credentials and client text out of logs, commits, tests and reports. Use synthetic examples.
  Never enable external processing by default. Do not run paid inference without approval.
- Use Python 3.14 and the frozen uv lock. Avoid dependency updates unrelated to the task.
  Run `uv sync --frozen` when setup is authorized, then
  `.venv/bin/python -m unittest discover -s tests -v` and `git diff --check`.
- Startup can create database tables. Run runtime checks with database and provider credentials
  explicitly empty, LangSmith tracing and Logfire export disabled, and no production settings.
  Bind only to loopback. Do not expose v1 sessions to the public.

## Engineering standards for every phase

- Use concise, professional names and documentation. Explain non-obvious decisions
  without generic AI-generated commentary, decorative banners or redundant abstractions.
- Do not use decorative emoji in source, comments, docstrings, logs, errors, commit
  messages, documentation or product UI. Use Lucide or accessible SVG icons.
  Preserve emoji in user input and legitimate Unicode fixtures and tests.
- Keep the repository production-ready. Remove unused imports, dead code and
  unnecessary dependencies when safe. Keep generated files and private data out of Git.
- Never fabricate functionality, evaluation results, test outcomes or research findings.
  Clearly label simulations and pending work. Update existing documentation and
  avoid unnecessary new files.
