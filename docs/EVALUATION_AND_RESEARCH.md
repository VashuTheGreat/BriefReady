# BriefReady — Evaluation and user research

The agreed Round 2 validation strategy combines **both quantitative AI evaluation and manual professional interviews**. We must **not** rely solely on an LLM grading its own output, and we must **never** report targets or planned work as achieved results.

---

## Release measurements · 30 December 2026

All runs below used the in-process v2 API without AI. Each row is a single sequential pass. The first release lock had 12 new team-authored synthetic requests across eight categories. Labels preceded the first run. SHA-256 of `evals/locked.py` was `92a4514691d821373ebc9dcd615db180f28b13a40c1da1ebbff2d8da14812e6e`. All sets are now inspected. The 24 audit inputs and narrative expectations came from the previous judge review. Numeric labels were added after inspection. They cannot reproduce its qualitative 10 pass, 9 partial and 5 fail grades.

| Rules set | n | Precision / recall / F1 (%) | Exact quotes and slices | Unsupported / confirmed | Invalid / tasks | Conflict matches / expected | Relevant / questions | Asked / critical gaps | Median / p95 ms |
|---|---:|---|---|---|---|---|---|---|---|
| Lock first | 12 | 93.33 / 91.80 / 92.56 | 60/60 | 3/42 | 2/18 | 5/6 | 40/50 | 27/27 | 1.60 / 43.391 |
| Lock replay | 12 | 98.33 / 96.72 / 97.52 | 60/60 | 0/39 | 0/16 | 6/6 | 42/51 | 27/27 | 4.72 / 38.245 |
| Development | 20 | 98.75 / 100 / 99.37 | 80/80 | 0/57 | 0/27 | 6/6 | 55/84 | 39/39 | 1.31 / 2.30 |
| Historical holdout replay | 12 | 98.28 / 100 / 99.13 | 58/58 | 0/47 | 0/23 | 2/2 | 33/49 | 24/24 | 1.48 / 36.065 |
| Judge replay | 24 | 98.90 / 100 / 99.45 | 91/91 | 0/58 | 0/28 | 6/6 | 79/107 | 54/55 | 1.23 / 3.946 |

Lock case 10 accepted three and five illustrations together and treated a muted colour preference as settled. Broader quantity comparison and subjective style review followed. Case 6 still combines a preview and Thursday deadline in one span. It misses both anchors. That confirmation and the historical redundant iOS finding are unaligned, excluded from the unsupported numerator and require manual review. All flagged pairs matched labels. The lock preserved 10/10 exclusions, 4/4 conditions and 3/3 optional items in both runs. A relevant question links to a labelled unresolved fact or gap. Asked coverage requires a top-five question linked to a labelled missing topic. The audit omitted one such link. These checks cannot establish meaning, calibration or usefulness on unseen requests.

Reproduce with the isolated test settings in README and `.venv/bin/python -m evals.run`, then repeat with `--holdout`, `--cohort audit` and `--cohort lockedReplay`. Add `--verbose` for synthetic misses. Only use `--write-results` to refresh reviewed replay aggregates and their frontend mirror. First-run results are retained separately. See [published counts](../evals/results.json).

### Live opt-in and optional evaluator

Three paired development cases (1, 4, 8) ran with Groq openai/gpt-oss-120b at temperature zero and no provider retries. Before the final count and style repair, all three passed the literal evidence gate, up from 0/6 on a different historical cohort. Both modes matched 13/13 labels with identical drafts. Rules engine times were 2.52, 1.14 and 0.93 ms. Assisted times were 1704.79, 1520.92 and 1868.64 ms. This does not establish a quality gain. Earlier exact rejection reasons were not retained. Private review now supplies clause boundaries and qualifiers as guidance. Local validation remains authoritative.

### Evaluator configuration review · 30 December 2026

The historical 404 was a Groq SDK NotFoundError. The [model catalogue](https://console.groq.com/docs/models) lists the previous Llama 3.3 70B model under enterprise access. That makes availability a plausible cause. No provider body or account entitlement was retained to confirm it. The SDK appends the [chat completions path](https://console.groq.com/docs/api-reference) to its host. Do not append another API prefix.

The optional runner now uses the same Groq-hosted GPT OSS 120B model as the earlier assisted check, with low reasoning effort, a 2,048 completion-token cap and [strict structured output](https://console.groq.com/docs/structured-outputs) for reason and score. Sharing a model introduces potential self-evaluation bias. The 12 offline schema tests exercised the SDK via a mock transport and emitted no scores. The approved live run below supersedes that configuration check.

### DeepEval semantic review · 30 December 2026

DeepEval 3.9.9 used its native GEval scorer with four custom rubrics. There are no separate built-in retrieval or QA scores. The task is to extract commitments and produce a brief. DeepEval judges output quality offline from the product workflow. The Evidence Gate checks support for confirmations at runtime.

The judge saw the original requests, actual generated briefs, mandatory tasks and conflict notices, keyed by case. We reused verified D1, D4 and D8 outputs from each mode and ran rules locally for A12, L5, L6, L7, L8 and A3. These nine previously inspected synthetic requests cover all eight categories. They include absent budgets, budget disagreement, revised deadlines, contradictory poster counts, style preferences, exclusions, withdrawals, optional features and conditional work. No new independent holdout was run. Development, first-run and inspected replay measurements above remain separate.

Each call scored one batch on a 0–10 integer scale normalized to 0–1. Pass requires at least 0.80. Faithfulness covers invented scope, negation, exclusions and optional or conditional language. Conflict handling covers detection and resolution. Clarification covers relevance and priority. Completeness covers omissions, consistency and brief quality. Subcriteria and individual cases have no separate scores. All 12 batches passed. Reasons below summarize the judge's comments.

| Call | Criterion | Mode | n | Score | Input / output tokens | Seconds | Reason |
|---|---|---|---:|---:|---:|---:|---|
| 1 | Faithfulness and scope | Challenge rules | 6 | 0.90 | 1541 / 170 | 0.785 | Conflicting poster counts and the withdrawn report stayed open. No invented obligations identified. Some wording was verbose. |
| 2 | Faithfulness and scope | Rules | 3 | 0.90 | 999 / 145 | 0.883 | Confirmed scope matched the requests, including the unresolved budget in D8. |
| 3 | Faithfulness and scope | Assisted | 3 | 0.90 | 999 / 143 | 0.680 | No invented or reversed commitments identified. D8 preserved the budget dispute. |
| 4 | Conflict handling | Challenge rules | 6 | 1.00 | 1553 / 177 | 0.833 | The report withdrawal and poster disagreement were visible. Neither became an automatic task. |
| 5 | Conflict handling | Rules | 3 | 0.90 | 1011 / 124 | 0.526 | D8 flagged the budget disagreement and asked which amount applies. |
| 6 | Conflict handling | Assisted | 3 | 0.90 | 1011 / 150 | 0.520 | D8 surfaced the budget conflict. No false alarms were identified. |
| 7 | Clarification quality | Challenge rules | 6 | 0.80 | 1541 / 161 | 0.627 | The judge wanted more explicit priority and questioned an empty task list. It gave no case-level failure score. |
| 8 | Clarification quality | Rules | 3 | 0.90 | 999 / 154 | 0.585 | The questions covered delivery and scope, including the D8 budget dispute. |
| 9 | Clarification quality | Assisted | 3 | 0.90 | 999 / 179 | 1.090 | The questions addressed dates and budget. The judge noted some redundant budget wording. |
| 10 | Completeness and brief quality | Challenge rules | 6 | 0.80 | 1547 / 232 | 0.783 | L5 lost credit because the conflicting poster counts left the mandatory task list empty. |
| 11 | Completeness and brief quality | Rules | 3 | 0.80 | 1005 / 206 | 0.781 | The brief covered deliverables. D4 used a vague Responsibilities label for an open decision. |
| 12 | Completeness and brief quality | Assisted | 3 | 0.80 | 1005 / 177 | 0.801 | D8 preserved both amounts for review. The judge found D4’s Responsibilities label imprecise. |

The two paired groups had identical evaluated content and identical scores. No assisted advantage was measured. One judge from the same model family may favor its own output. Batch scoring can hide individual errors. On L5, omitting mandatory poster tasks until quantities agree was deliberate. The judge penalized the omission. The D4 responsibilities label was vague. Manual inspection also found a redundant domain question on A3. Human research remains pending.

Groq SDK 1.7.0 sent 12 successful POSTs to `https://api.groq.com/openai/v1/chat/completions` with temperature zero and no retries. All responses identified `openai/gpt-oss-120b` and parsed under the strict schema. The [model limits](https://console.groq.com/docs/models) are 131,072 context and 65,536 completion tokens. The 8,000 tokens/minute response limit matched the [free plan](https://console.groq.com/docs/rate-limits). Usage was 14,210 prompt and 2,018 completion tokens in 8.894 seconds of cumulative call time excluding pacing. No billing statement was available.

For audit, see [aggregate data](../evals/results.json) under `semantic` and [rubrics](../evals/judge.py). With the original local synthetic pairs in ignored `evals/private/paired.json`, run `.venv/bin/python -m evals.provider --prepare` with credentials empty and tracing disabled. This regenerates the input for the recorded SHA-256. In an isolated environment with the versions above, `python evals/judge.py` checks plumbing with mock transport only. Raw outputs and pairs stay private. A clean checkout can verify aggregates but lacks the saved pairs. Any live rerun requires new approval. Scores may vary.

## 1. Round 2 evaluation targets and historical results

| Measure | Target or method | Actual status |
|---|---|---|
| Unsupported confirmed requirements | Aim for zero on the labelled set | Development 0/57, first holdout 1/38, inspected rerun 0/38 with one unaligned |
| Explicit requirement recall | Original target ≥80% | Development 79/79, first holdout 45/57 (78.95%), inspected rerun 48/57 (84.21%) |
| Exact quotations and offsets | Verify every source-backed confirmed and unclear item | Development 80/80, first holdout 57/57, inspected rerun 58/58. Aligned 79/80, 55/57 and 57/58 respectively |
| Labelled requests | 12–20 across all eight categories | 20 development and 12 separate holdout requests, all eight categories |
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

### 2.3 Development benchmark · 30 December 2026

The [v1.0 dataset](../evals/dataset.py) contains 20 project-team-authored
synthetic messages with labels defined before scoring. The same cases informed
rule changes. The following table preserves the original Phase 4B results.
Section 2.4 reports the later evaluation. Independent human grading is pending.

From the repository root, run `.venv/bin/python -m evals.run --paired`
for local rules and the saved comparison cohort. Use `--verbose` separately
to inspect synthetic mismatches. The [runner](../evals/run.py) posts to
FastAPI via ASGI, validates each response and reports micro-averages.
Compare current counts with the releaseDevelopment field in the [published aggregates](../evals/results.json).
The rules, paired and optIn fields preserve the original run. Replaying the
six cases on updated rules is not a new matched live comparison.
Only an explicitly authorized `--live` run may contact Groq. It uses the
existing server settings and stops on provider failure. No live rerun is
needed to reproduce the deterministic scores.

| Check | Rule and measured outcome |
|---|---|
| Match | Process shortest source quotes first. A valid slice must contain exactly one labelled code-point anchor at its annotated occurrence. Each label can be used once. Duplicate, invalid, ambiguous or unmatched findings earn no credit and go to manual review. Require matching status and scope plus a verbatim statement. This conservative proxy can penalize valid paraphrases and miss nuance outside the anchor. |
| Explicit extraction | Includes exclusions and unresolved statements, excludes inferred gaps. Precision 78/80 (97.50%), recall 78/79 (98.73%), F1 156/159 (98.11%). |
| Evidence | 80/80 quotes occur verbatim, 80/80 equal the original Unicode slice with exclusive end, 79/80 align to an annotated occurrence. |
| Scope and support | 78/79 aligned items have the correct qualifier. Among 56 confirmations, zero aligned claims violated the match rule (0%) and zero were unaligned. Report unaligned confirmations separately until adjudicated. |
| Conflicts | Compare unordered pairs of aligned IDs once per labelled pair. Precision 6/6 flagged pairs and recall 6/6 expected pairs. Undefined if denominator is zero. |
| Gaps | 39/39 expected topics appeared in missing rows under the runner's topic patterns. Extra gaps are not scored. |
| Mandatory entries | 0/28 invalid. Each must link to a correct confirmed, required label. |
| Question relevance | Score one if the question ends in a question mark and links to a labelled missing topic or aligned unresolved fact, zero otherwise. 53/87 (60.92%). The other 34 need human judgement for usefulness. |
| Timing and fallback | One sequential pass, wall time from POST through response including server validation, excluding sleep and local scoring. Median and nearest-rank p95 were 1.14 and 1.877 ms. All 20 used rules, zero fallbacks. Includes cold start, excludes browser and hosting latency. |

The first pass recovered 67/79 labels. It missed competing poster quantities
and flagged generic mobile scope against iOS-only support. Changes addressed
quantity, platform, imperative action and responsibility handling. Case 14
still treated “Target local students” as unclear. Its campaign heading was
the one unaligned finding. No manual credit was added.

**Matched opt-in run.** Cases 1, 4, 7, 9, 12, 14, 16 and 19 were selected
in advance. With Groq `openai/gpt-oss-120b` and the 10-second engine timeout,
five structured outputs failed review. Individual rejection reasons were not
recorded. HTTP 429 on case 14 ended testing. All six API requests completed
in rules fallback (6/6), zero in AI-assisted mode. Cases 16 and 19 were skipped.

| Same first six cases | Precision | Recall | F1 | Median ms | p95 ms |
|---|---|---|---|---|---|
| Local rules | 23/25 | 23/24 | 93.88% | 1.36 | 35.119 |
| Opt-in with fallback | 23/25 | 23/24 | 93.88% | 1787.22 | 2526.049 |

Provider wait is included. Accepted AI accuracy is unavailable. Neither cohort
contained labelled conflict pairs. No participant outcomes follow from these tests.

### 2.4 Phase 4E reliability check · 30 December 2026

The new [holdout](../evals/holdout.py) covers all eight categories. Its 12
synthetic messages and 57 labels were authored by the project team and frozen
before the first rules run. The table preserves that first run. The team
later used two failures to change the engine. The current runner measures
regression on previously inspected cases. The original matching rules are unchanged. Release runs add modality and asked-gap counts.

| Measure | Updated development (20) | First holdout (12) |
|---|---|---|
| Precision | 79/80 (98.75%) | 45/57 (78.95%) |
| Recall | 79/79 (100%) | 45/57 (78.95%) |
| F1 | 99.37% | 78.95% |
| Verbatim quotes and valid slices | 80/80 each | 57/57 each |
| Aligned occurrence | 79/80 | 55/57 |
| Correct qualifier | 79/79 | 45/55 |
| Unsupported confirmations | 0/57 | 1/38 (2.63%), two more unaligned |
| Invalid mandatory entries | 0/28 | 2/18 |
| Conflict precision and recall | 6/6 each | 2/2 each |
| Critical gaps | 39/39 | 24/24 |
| Question relevance | 55/84 (65.48%) | 29/55 (52.73%) |
| Median / p95 in ms | 1.15 / 2.148 | 1.38 / 35.837 |

Holdout recall fell short of 80%. Case 7 confirmed subjective tone as a task.
Case 1 combined two anchors in one mandatory entry. Case 3 also extracted
a platform already covered by an app requirement. The latter two confirmations
were unaligned and received no credit. Exact quoting alone does not establish
scope correctness. Some unfamiliar imperatives remained unresolved.

#### Review of all 34 original uncredited questions

IDs below are one-based development cases. These are internal judgements,
separate from automated scores. No exact duplicate prompts were found.

| Classification | Cases and topics | Count |
|---|---|---|
| Relevant omissions outside the critical labels | Budget 7, 10, 13. Schedule 11. Site structure 3. | 5 |
| Reasonable but generic requests for input ownership | 2, 3, 4, 6, 7, 9, 10, 11, 13, 19, 20 | 11 |
| Generic sign-off prompts | 1, 4, 5, 6, 11, 14, 15, 16, 17, 18 | 10 |
| Already or partly answered | Rebuild scope 2, manager duties 8, explicit audience 14 and 15, client approval 17 | 5 |
| Low-priority general outcome despite concrete deliverables | 19, 20 | 2 |
| Irrelevant title question | 14 | 1 |

Ownership and sign-off prompts now use project-specific inputs and checks.
An explicit role, stated audience or rebuild instruction can suppress redundant
questions. Coordination is separated from an already named approver. Likely
titles remain visible for review. Conditions, optional work and unclear costs
receive distinct prompts. Higher priority goes to concrete decisions before
generic follow-ups, with a maximum of five. The unchanged rubric still gives
no credit to 29 development questions in that run. It cannot measure user preference.

#### AI review diagnostic limits

Five historical structured results failed after candidate generation. No
per-candidate causes were retained. Mocked graph responses reproduced a
terminal punctuation boundary mismatch and contradictory status suggestions.
The private schema now requests identical literal claim and evidence strings.
Review checks full raw source slices before comparing clause boundaries.
Duplicate conflicting statuses, partial confirmations and unsupported quotes
fall back. No live requests were made in Phase 4E. Accepted AI accuracy
remains unavailable.

### 2.5 Release correction · Previously inspected cases

The original `holdout` and `development` aggregates are preserved in
[results.json](../evals/results.json). The same frozen labels and scorer
were used for `postCorrection` and `developmentPostCorrection`. Run
`.venv/bin/python -m evals.run --holdout` for the inspected rules-only
regression. These cases were used to correct the engine and cannot
independently validate the revised rules.

| Measure | First holdout | Post-correction on the same 12 requests |
|---|---|---|
| Unsupported confirmations | 1/38, two unaligned | 0/38, one unaligned |
| Invalid mandatory checklist entries | 2/18 | 0/18 |
| Precision | 45/57 (78.95%) | 48/58 (82.76%) |
| Recall | 45/57 (78.95%) | 48/57 (84.21%) |
| F1 | 78.95% | 83.48% |
| Exact quotations and slices | 57/57 each | 58/58 each |
| Labelled occurrence | 55/57 | 57/58 |
| Qualifier accuracy | 45/55 | 48/57 |
| Conflict precision and recall | 2/2 each | 2/2 each |
| Critical gaps | 24/24 | 24/24 |
| Question relevance | 29/55 | 30/56 |

The museum request explicitly required a bilingual website and searchable
archive. The original combined span covered both anchors and failed the
one-to-one checklist test. Both now retain separate source spans. The tone
instruction in case 7 now leaves “friendly” open for clarification. The extra
platform finding in case 3 is still unaligned and excluded from the checklist.
Zero flagged confirmations does not establish that every confirmation is
correct. The 20 development cases reproduced the earlier Phase 4E counts
and rates. No live provider request was used for this correction.

### 2.6 Independent Human Review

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

## 4. Short usability study · Ready to share

**Status:** No participants or results supplied. This 5–8 minute task study is
separate from the longer discovery interview above. Recruit 5–8 volunteers from
freelancers, designers, developers, students with project experience and small
teams. Use a fresh workspace, rules only, with the synthetic text below.

### Invitation and consent · 30 seconds

> Would you like to try two short project briefing tasks? We are testing the
> product. Participation is voluntary. You can skip a question or stop at any
> time. Use the supplied fictional messages only. We record anonymous timings,
> completion, ratings and paraphrased comments. No names, recordings or private
> project data are needed. Results may appear in aggregate in our hackathon
> submission. Do you agree to participate?

Proceed only after an explicit yes. Record consent separately from the answer
sheet. Discard the session on withdrawal. Use random study IDs. Keep completed
forms in `research/private/`, never beside the public
[blank CSV](../research/anonymous-template.csv). Delete raw notes after checking
the aggregate. Avoid publishing small groups or identifying quotes.

### Task cards · About 2½ minutes per task

> **A** Build a modern website for our bakery. Include a menu and a contact form.
> Deliver within 7 days. The deadline is 21 days. No online payments.
>
> **B** Build a simple website for our studio. Include a gallery and a booking
> form. Deliver within 10 days. The deadline is 24 days. No customer accounts.

Rotate four sequences in order of arrival. Use manual A then assisted B,
assisted A then manual B, manual B then assisted A, assisted B then manual A.
Do not reuse a message for the same participant. With small numbers, report
the actual sequence counts and possible learning or fatigue effects.

> Read the message. Identify what must be delivered, an excluded feature,
> a vague phrase and a missing decision. Check one requirement against the
> original words. Ask about the two dates. Incorporate the client's reply,
> then produce a brief you could share. Copy it or export a PDF.
>
> For the manual task use your usual plain text editor. For the assisted task
> paste the text into BriefReady, review a source highlight, open Questions,
> enter and analyze the answer, choose the agreed scope and confirm it.
> Review and approve the Brief before copying or printing. Leave AI off.

Only after the date question, supply “Deliver within 21 days” for A or
“Deliver within 24 days” for B. Start each timer on first sight of the card
and stop at copy or export, including corrections. Stop after three minutes
per task and record incomplete attempts separately. A complete task preserves
both features and the exclusion, cites one source phrase, flags vague style
and missing budget, uses only the corrected date and yields a copied or exported
brief. Record whether evidence and approval worked. Note any facilitator help.
Use a disposable local clipboard or test document and clear it afterwards.

Use a private copy of [the blank template](../research/anonymous-template.csv). Record consent first, project experience in broad bands and synthetic or approved anonymized task IDs. Keep any permitted redacted material outside Git. Ask after each task how clearly the brief separates agreed work and open decisions, from 1 to 5. Record each method separately. Never infer missing ratings. For the wider 12–20 request comparison, rotate matched cards across participants so each request gets manual and assisted outputs from different people. Report paired-by-request results separately from paired-by-participant results. Two pilot cards alone do not fulfill that promise.

### Exit questionnaire · 1 minute

> Please rate each statement from 1 (strongly disagree) to 5 (strongly agree).
> You may skip any question.
>
> 1. I found BriefReady easy to use.
> 2. I could tell confirmed work from open decisions.
> 3. I feel confident explaining the final scope to the client.
> 4. Where did you hesitate or get stuck?
> 5. What one change would help you most?

Report completions over attempts per method, paired medians and paired time
differences for complete pairs, counts and medians for each rating, and
anonymized issues with frequencies. Never turn a missing response into zero.
