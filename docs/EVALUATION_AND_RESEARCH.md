# BriefReady — Evaluation & User Research Plan

The agreed Round 2 validation strategy combines **both quantitative AI evaluation and manual professional interviews**. We must **not** rely solely on an LLM grading its own output, and we must **never** report targets or planned work as achieved results.

---

## 1. Round 1 Proposal Targets vs Round 2 Expanded Plan

| Item | Round 1 Proposal Target | Round 2 Master Plan Target | Current Actual |
| --- | --- | --- | --- |
| Unsupported confirmed items | `0` on labelled test set | As close to `0` as possible | Pending evaluation |
| Requirement recall | `≥80%` | Measured alongside precision & F1 | Pending evaluation |
| Labelled sample requests | `12–20` | `30–50` across project categories | Not yet created |
| Professional interviews | `5–8` | `5–8` | Not yet conducted |

---

## 2. Quantitative AI Evaluation Plan

### 2.1 Labelled Ground-Truth Dataset

Target: **30–50** project requests across multiple categories (generic scope):

| Category | Target Examples |
| --- | --- |
| Website development | 8 |
| Mobile applications | 6 |
| UI/UX design | 6 |
| Software / dashboard | 6 |
| Marketing / business | 6 |
| Other / custom projects | 4–18 |

**Required labels per test case:**

- Expected requirements & category
- Expected status (`confirmed` / `unclear`)
- Exact evidence quote & character offsets
- Ambiguous phrases
- Contextually relevant missing information
- Conflicts / contradictions (if any)
- Expected clarification questions

**Data provenance rules:**

- Synthetic test cases are allowed for category coverage, **explicitly labelled as synthetic**.
- Real client requests may only be used with permission and with all personal/confidential details anonymized.

### 2.2 Metrics to Measure & Report

| Metric | Definition / What It Proves |
| --- | --- |
| **Precision** | Correct extracted requirements ÷ Total extracted requirements |
| **Recall** | Correct extracted requirements ÷ Total ground-truth requirements |
| **F1 score** | Harmonic mean of Precision and Recall |
| **Evidence accuracy** | How often quote & offsets match and genuinely support the requirement |
| **Unsupported-confirmed rate** | Unsupported confirmed requirements ÷ Total confirmed requirements |
| **Ambiguity classification** | How well genuinely vague wording is flagged |
| **Question relevance** | Whether generated questions are useful, necessary, and tied to open gaps |
| **Latency** | Analysis execution time per request |
| **Schema validation & fallback checks** | Whether responses reliably conform to Pydantic schemas / handle LLM errors |

**Reproducibility rule:** Define the scoring rubric before running evaluation, and record the **dataset version**, **run date**, **model/config**, and **saved raw outputs**.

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

### 3.5 Recruitment Channels

- LinkedIn connections & professional communities
- Local design/development groups
- College alumni & startup communities
- Freelance designers and developers
