# BriefReady — Project Overview (What & Why)

**Team:** Next Big Thing (Siddharth Singh — Team Leader, Vansh Sharma — Team Member)  
**Hackathon:** HackTheFuture — We Code Coders (Round 2)  
**Tagline:** *Clarity before commitment.*

---

## 1. What Are We Building?

**BriefReady** is an AI-powered **requirements clarification and project-brief generation tool**.

It takes an unstructured, vague client message (from WhatsApp, email, chat, or meeting notes) and converts it into a **clear, reviewable, evidence-backed project brief** *before* development or design work begins.

The following describes the Round 2 target. See [verified progress](PROGRESS.md) for current functionality.

1. Extracts requirements, constraints, dates, budgets, and responsibilities.
2. Separates information into clear categories:
   - **Confirmed** — explicitly supported by the client's exact words.
   - **Unclear** — mentioned, but ambiguous or open to interpretation.
   - **Missing** — contextually important decisions the client did not specify.

   The separate `conflicts` collection links contradictory `unclear` items and explains the disagreement. There are only three requirement statuses.
3. Attaches **exact source quotes and character offsets** to each source-backed confirmed or unclear item so the user can verify it directly against the original text.
4. Generates **prioritized clarification questions** to resolve gaps with the client.
5. Produces an **editable final project brief** (plus deliverables checklist) ready to copy. Print-friendly PDF export is P1.
6. Includes an **evaluation & research view** showing real test metrics and findings from professional interviews.

> **Important:** BriefReady is **not** just a generic AI summarizer or chatbot. Its core purpose is identifying uncertainty and grounding every confirmed requirement in evidence *before* a team commits to scope.

---

## 2. Why Are We Building It?

### The Real-World Problem

Clients routinely send informal, incomplete project requests. Example:

> “I need a modern website for my clothing brand. It should have product listings, payment integration and an attractive design. I need it ASAP.”

If a freelancer, designer, or developer starts working immediately on assumptions:

- **What is actually clear:** clothing brand website, product listings, payment integration.
- **What is ambiguous:** “modern”, “attractive”, “ASAP”.
- **What is missing:** number of pages, product count, payment gateway, content/image ownership, budget, exact deadline, and acceptance criteria.

Assuming answers to those gaps leads to **misunderstandings, extra revisions, rework, missed deadlines, scope disputes, and wasted time and money**.

In our Round 1 proposal, we cited **PMI (2014)** research identifying inaccurate requirements management as a primary cause in **47% of unsuccessful projects**.

### Questions BriefReady Helps Answer Before Work Starts

1. What exactly has the client asked for?
2. Which requirements are directly supported by the client's message?
3. Which statements are vague and need clarification?
4. What important information is missing?
5. Are any requirements contradictory?
6. What should we ask the client next (and in what priority)?
7. What can safely go into the confirmed project brief right now?
8. What decisions are still unresolved?

---

## 3. Target Users

- Freelancers (developers, designers, consultants)
- Small digital / software agencies
- Project managers and founders scoping client work
- Student project teams and startup teams

---

## 4. Core Differentiator: Grounded by Design (Evidence Gate)

Most simple AI wrappers send a prompt to an LLM and display whatever comes back. BriefReady uses a stricter approach called **Grounded by Design**:

- **The LLM never directly decides what is "confirmed".**
- A backend **Evidence Gate** validates every candidate requirement against the original client text.
- A source-derived requirement can only be marked **confirmed** if:
  1. Its `source_quote` is an exact substring of the original request.
  2. Its character offsets (`start_offset`, `end_offset`) point to that exact substring.
  3. Its statement preserves the meaning of the quoted text (quote match alone is not enough).
- Unsupported AI guesses (for example, inventing “Google authentication” or “7-day delivery” when the client never mentioned them) are **rejected or downgraded**, never silently shown as confirmed facts.
- If a model fails or returns invalid output, a **deterministic rule-based fallback** keeps the workflow reliable.

---

## 5. Agreed Round 2 Scope (Locked)

Two key scope decisions were confirmed during planning:

1. **Project coverage: Generic (all project types)** — not limited to websites or software.
2. **Validation plan:** Evaluate 12–20 labelled requests and seek 5–8 consenting professionals where feasible. Report shortfalls.

### Supported Project Categories

- Website and web application
- Mobile application
- General software or internal tool
- Dashboard and data product
- UI/UX or graphic design
- Marketing and content work
- Business or operational project
- Other / custom project

**Context rule:** Do not force every project into website-specific missing fields. For example, a marketing campaign may need audience, channels, and campaign goals rather than a tech stack; missing fields must only be flagged when relevant to that project.

### Three Round 1 Promised Improvements (Mandatory for Round 2)

These three original commitments fall under progress against the original plan. The separate 15 marks cover the new Round 3 proposals in Section 8.

1. **Exact source quote highlighting** — clicking/reviewing a requirement highlights its supporting text in the original message.
2. **Prioritized clarification and conflict detection** — surface contradictory constraints and put high-impact questions first.
3. **Editable brief and confirmation checklist** — let users review, edit, confirm, and copy requirements/briefs.

---

## 6. End-to-End User Journey

```text
1. Go directly to `/workspace` or enter from the concise landing page at `/`. See `/evaluation` for methodology, measured results, research findings and limitations.
2. Paste raw client request (optionally select a project category)
3. Click "Analyze"
4. Backend runs local rules and evidence validation. Existing LangGraph analysis is optional with explicit consent. Public analysis is stateless and needs no login, database or AI key.
5. View Confirmed, Unclear, Missing items and Conflicts side-by-side with original text
6. Review evidence quotes; confirm, edit, reject, or add requirements manually
7. Review prioritized clarification questions, edit if needed, and copy to send to client
8. (Manual loop for Round 2) Enter answers separately and rerun analysis. Review human decisions separately from original evidence and preserve source offsets.
9. Generate and edit final structured project brief + deliverables checklist
10. Copy the edited brief and questions. P1 browser PDF export must not delay copying.
```

---

## 7. Deliberately Out of Scope for Round 2

To deliver a complete, reliable core product before the deadline, we are **not** building:

- User registration, login, or complex account management
- Subscriptions or payment processing
- Team collaboration or shared workspaces
- Full project-management features
- CRM integrations or email automation
- Additional autonomous agents or replacement of the existing LangGraph orchestration
- Large-scale cloud databases or heavy infrastructure
- Real-time collaborative editing

---

## 8. Round 2 vs Round 3

- **Round 2 goal:** Submit a **complete, working, deployed, tested, and documented** core product — not a partial demo.
- **Round 3 planned improvements:** The 15-point criterion asks Round 2 submissions to propose **three new meaningful improvements** reserved for the next stage:
  1. **Client clarification loop** — send/share questions with the client, collect answers, and propose brief updates for approval.
  2. **Brief versioning and scope-change tracking** — compare brief versions and track what changed after client decisions.
  3. **Advanced acceptance criteria and project-readiness assessment** — convert confirmed requirements into measurable, testable completion criteria and readiness checks.

These three items are **planned future improvements**, not Round 2 build blockers and must not be reported as completed.

---

## 9. Product Quality Principles

1. **Evidence before confidence** — a confidence score never replaces exact source evidence.
2. **No invented facts** — missing information stays missing until confirmed.
3. **Context matters** — flag missing fields and ask questions only when relevant to the project type.
4. **Human control** — users can always review, edit, confirm, or reject AI output.
5. **Explainability** — clearly explain why a phrase is unclear or why two items conflict.
6. **Graceful failure** — handle model/API errors cleanly with fallback behavior or clear retry options.
7. **Honest evaluation** — report real measured numbers and limitations, never fabricated metrics.
8. **Privacy** — avoid storing unnecessary personal or confidential client data by default.
9. **Simple UX** — make confirmed vs unresolved status instantly obvious.
10. **Reliable demo** — a working end-to-end public flow beats unfinished extras.

---

## 10. Reference Sources

- Original Round 1 documents referenced in `Round2_selection.md` (absent from this checkout):
  - `BriefReady_Problem_Statement.docx` (Google Docs link preserved in `Round2_selection.md`)
  - `BriefReady_Next_Big_Thing_Round_1_Proposal.pdf` (submitted 26 December 2026; Google Drive link preserved in `Round2_selection.md`)
- Historical specification `objective.md` is absent. See the [current plan](MASTER_PLAN.md) and [API contract](API_CONTRACT.md).
