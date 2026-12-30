# BriefReady — Evaluation & User Research Plan

The agreed Round 2 validation strategy combines **both quantitative AI evaluation and manual professional interviews**. We must **not** rely solely on an LLM grading its own output, and we must **never** report targets or planned work as achieved results.

---

## 1. Round 2 evaluation targets

| Measure | Target or method | Actual status |
|---|---|---|
| Unsupported confirmed requirements | Aim for zero on the labelled set | Unmeasured |
| Explicit requirement recall | Original target ≥80% | Unmeasured |
| Exact quotations and offsets | Verify every source-backed confirmed and unclear item | Unmeasured |
| Labelled requests | 12–20 across all eight categories | Pending |
| Professional interviews | 5–8 consenting participants where feasible | No findings recorded |
| Brief preparation time | Compare manual and assisted completion times | Unmeasured |

Publish methods, actual sample sizes, measured results, failure examples and limitations
on `/evaluation`. Explain recruitment or coverage shortfalls. Keep the Phase 0
contract tests separate from extraction metrics and participant results.

## 2. Quantitative evaluation plan

### 2.1 Labelled ground-truth dataset

Plan one request per [supported category](PROJECT_OVERVIEW.md) and 4–12 more
covering negation, optional scope, contradictions, ambiguous language, Unicode
and multiline sources. Evaluate gaps in context. A design project need not specify
a payment gateway. Keep web, mobile, general software, dashboards, design,
marketing, business operations and other projects distinct.

**Required labels per test case:**

- Expected requirements & category
- Expected status (`confirmed` / `unclear` / `missing`)
- Exact quote and code-point offsets for source items, null evidence for gaps
- Ambiguous phrases
- Contextually relevant missing information
- Separate conflicts linking unresolved unclear items
- Expected clarification questions

**Data provenance rules:**

- Synthetic test cases are allowed for category coverage, **explicitly labelled as synthetic**.
- Real client requests may only be used with permission and with all personal/confidential details anonymized.

### 2.2 Metrics to Measure & Report

| Metric | Definition / What It Proves |
| --- | --- |
| **Precision** | Correct extracted requirements ÷ Total extracted requirements |
| **Recall** | Correctly matched explicit requirements ÷ all annotated explicit requirements, each counted once |
| **F1 score** | Harmonic mean of Precision and Recall |
| **Exact quote accuracy** | Verbatim quotations ÷ all source-backed confirmed and unclear items, counting absent quotes as errors |
| **Offset accuracy** | Items matching the annotated occurrence and exact original slice ÷ the same denominator |
| **Unsupported confirmed count** | Count confirmed claims without semantic support, including reversed negations and ignored conditions, even when the quote matches |
| **Unsupported-confirmed rate** | Unsupported confirmed requirements ÷ Total confirmed requirements |
| **Ambiguity classification** | How well genuinely vague wording is flagged |
| **Question relevance** | Whether generated questions are useful, necessary, and tied to open gaps |
| **Latency** | Analysis execution time per request |
| **Schema validation & fallback checks** | Whether responses reliably conform to Pydantic schemas / handle LLM errors |

**Reproducibility rule:** Define the scoring rubric before running evaluation, and record the **dataset version**, **run date**, **model/config**, and **anonymized evaluation outputs**. Report counts and denominators. Mark undefined rates as unavailable.

### 2.3 Independent Human Review

Where feasible, **two reviewers** independently evaluate a selected subset on:

1. Requirement extraction correctness
2. Evidence quote correctness & support
3. Ambiguity detection quality
4. Missing-information sensibility
5. Clarification question usefulness
6. Final project brief usefulness

Record disagreements and document how they were resolved before publishing final human-reviewed figures.

---

## 3. Manual Professional Interview Plan

### 3.1 Target Participants (5–8 People)

Recruit people who genuinely receive client requirements and deliver projects:

| Role | Target Count | Focus |
| --- | --- | --- |
| UI/UX designers | 2 | Interpreting vague design requests & revisions |
| Freelance developers | 2 | Requirement gathering, scope creep, client communication |
| Project managers / agency owners | 1–2 | Estimation, acceptance criteria, delivery risks |
| Other relevant professionals | 0–2 | Broader generic project workflows |
| **Total** | **5–8** | |

### 3.2 Format, Ethics & Privacy

- **Duration:** 10–15 minutes
- **Mode:** Google Meet, phone, or in-person
- **Language:** Hindi or English
- **Consent:** Explain the purpose clearly; record **only** with explicit permission, otherwise take written notes.
- **Privacy:** Do not collect confidential client data; anonymize participant notes before citing in any report.
- **Integrity:** Never invent interviews, participant quotes, or satisfaction scores.

### 3.3 Interview Script (10 Questions)

**Introduction:**  
> Hi! We are developing BriefReady, a tool that converts vague client requests into structured, evidence-backed project briefs. We would like to understand your actual experience with client requirements. This interview should take around 10–15 minutes.

1. What is your professional role and how long have you worked in this field?
2. How do clients normally communicate project requirements to you?
3. What information is most commonly missing from client requests?
4. Can you describe a situation where unclear requirements caused extra work or revisions?
5. How do you currently prepare a structured project brief?
6. Which requirements do you consider most important to clarify before starting work?
7. Would a tool that separates confirmed, unclear, and missing requirements be useful? Why?
8. Would you trust an AI to identify requirements if it showed the exact original client quotation as evidence?
9. Which output would be most useful: requirement list, clarification questions, project brief, or deliverables checklist?
10. What would you change or add to our proposed product?

**Closing:** Ask whether the participant would test the BriefReady prototype and share feedback.

### 3.4 What to Publish After Interviews

- Anonymized participant role distribution & interview dates
- Consent / recording status
- Common missing-detail patterns & rework stories
- Most requested features & prototype usability feedback
- Honest count of participants who found the tool useful
- Concrete product changes actually made because of feedback
- Known limitations

### 3.5 Manual versus assisted brief preparation

With consent, give each participant two comparable synthetic requests. Alternate
which method they try first. Time from reading the request to a reviewed, copy-ready
brief, including corrections. Apply the same quality checklist to both. Report
paired sample size, median minutes per method, paired differences and incomplete
attempts. Distinguish interview participation from completed timing comparisons.
If timing is infeasible, state why and make no time-saving claim.

### 3.6 Recruitment Channels

- LinkedIn connections & professional communities
- Local design/development groups
- College alumni & startup communities
- Freelance designers and developers
