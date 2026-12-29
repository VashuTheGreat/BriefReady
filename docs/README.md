# BriefReady Documentation Guide

Welcome to the `docs/` folder for **BriefReady** (Team **Next Big Thing**, HackTheFuture — We Code Coders).

This file tells you **what each document covers** and **the best order to read them**, whether you are a teammate starting development, reviewing scope, preparing research, or checking current progress.

---

## Quick Reading Order

If you are opening this project for the first time, follow this sequence:

1. **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** — *Start here.* Explains **what** we are building, **why** we are building it, the real-world problem, core value (**Grounded by Design**), agreed Round 2 scope, and what is intentionally out of scope.
2. **[BUILD_SPEC.md](BUILD_SPEC.md)** — Technical blueprint: Modules A–F, system architecture, frontend screens, API routes (`/api/v1/*`), data schema, evidence validation rules, security expectations, target folder structure, and the 100-mark Round 2 judging rubric.
3. **[EVALUATION_AND_RESEARCH.md](EVALUATION_AND_RESEARCH.md)** — How we will prove BriefReady works honestly: ground-truth dataset plan, quantitative metrics, human review method, and the 5–8 professional interview plan (script + ethics).
4. **[Status.md](Status.md)** — Progress tracker showing what has been verified in the repository and what remains to build, test, research, deploy, and submit.

---

## Documents in This Folder

| File | Purpose | Read it when you need to... |
| --- | --- | --- |
| [README.md](README.md) | Navigation & reading guide | Know where to find information quickly |
| [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | Product vision, problem & scope | Understand *what* BriefReady is, *why* it matters, and Round 2 vs Round 3 boundaries |
| [BUILD_SPEC.md](BUILD_SPEC.md) | Engineering specification | Implement frontend, backend, API routes, schemas, Evidence Gate, or check judging criteria |
| [EVALUATION_AND_RESEARCH.md](EVALUATION_AND_RESEARCH.md) | Validation & interview plan | Build the labelled dataset, run evaluation metrics, or conduct & report interviews |
| [Status.md](Status.md) | Progress tracker | See the checked repository snapshot, completed planning work, remaining implementation/research/deployment tasks, and the Round 2 completion bar |

---

## Recommended Path by Role

- **Just joined / need clarity fast:** [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) → [Status.md](Status.md)
- **Building the backend / AI engine:** [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) (Sections 4–5) → [BUILD_SPEC.md](BUILD_SPEC.md) → [Status.md](Status.md)
- **Building the frontend / UI:** [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) (Sections 3 & 6) → [BUILD_SPEC.md](BUILD_SPEC.md) (Modules A/C/D/E, Screens, API contract)
- **Working on evaluation & interviews:** [EVALUATION_AND_RESEARCH.md](EVALUATION_AND_RESEARCH.md) → [Status.md](Status.md)
- **Preparing submission / checking readiness:** [Status.md](Status.md) → [BUILD_SPEC.md](BUILD_SPEC.md) (Judging Criteria) → [EVALUATION_AND_RESEARCH.md](EVALUATION_AND_RESEARCH.md)

---

## Source Planning Files (Repo Root)

These docs consolidate and organize the agreed plan from:

- [objective.md](../objective.md) — Round 2 Master Build Document (agreed scope, architecture, API routes, evaluation, interviews, Definition of Done).
- [Round2_selection.md](../Round2_selection.md) — Exported ChatGPT planning conversation referencing the Round 1 proposal, original problem statement, judging criteria (100 marks), security commitments, and timeline.

> **Source of truth rule:** Planned features, interviews, datasets, evaluation metrics, and deployments must **never** be marked as completed in these docs until they have actually been built, run, and verified. The latest repository check is recorded in [Status.md](Status.md).

---

## Keeping Docs Accurate

Whenever a milestone finishes:

1. Update checkboxes, counts, and repo state in [Status.md](Status.md).
2. If an API route, schema field, or architecture decision changes during coding, update [BUILD_SPEC.md](BUILD_SPEC.md) so teammates stay aligned.
3. Record real evaluation numbers and interview findings in [EVALUATION_AND_RESEARCH.md](EVALUATION_AND_RESEARCH.md) (or in a dedicated `research/research_report.md` once created) — never fill in placeholder or fabricated metrics.
