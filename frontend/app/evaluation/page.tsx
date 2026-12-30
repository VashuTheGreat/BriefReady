import Link from "next/link";
import { ArrowRight } from "lucide-react";
import data from "@/lib/evaluation-results.json";
export const metadata = { title: "Evaluation" };
const {
  semantic,
  locked: rules,
  lockedReplay: replay,
  releaseDevelopment,
  releaseReplay,
  audit,
  rules: baseline,
  holdout,
  postCorrection: corrected,
  paired,
  optIn,
} = data;
const h = holdout.counts;
const { percent: p, counts: c } = rules;
const measures = [
  [
    "Precision",
    p.precision,
    c.tp,
    c.predicted,
    "Source findings that match one label, its status and its scope.",
  ],
  [
    "Recall",
    p.recall,
    c.tp,
    c.expected,
    "Labelled requirements recovered once, including restrictions and unresolved statements.",
  ],
  [
    "Verbatim quotations",
    p.quote,
    c.quotes,
    c.predicted,
    "Quotes found in the untouched request.",
  ],
  [
    "Valid offsets",
    p.offset,
    c.offsets,
    c.predicted,
    "Exact Unicode slices, with an exclusive end.",
  ],
  [
    "Labelled occurrence",
    p.aligned_offset,
    c.aligned,
    c.predicted,
    "Source spans aligned to one labelled occurrence.",
  ],
  [
    "Scope qualifiers",
    p.qualifier,
    c.scope,
    c.aligned,
    "Correct qualifiers among aligned findings.",
  ],
  [
    "Conflict precision",
    p.conflict_precision,
    c.detected,
    c.flagged,
    "Flagged pairs matching a labelled conflict.",
  ],
  [
    "Conflict recall",
    p.conflict_recall,
    c.detected,
    c.conflicts,
    "Labelled conflicts detected.",
  ],
  [
    "Critical gaps",
    p.missing,
    c.covered,
    c.gaps,
    "Annotated missing topics present in the gap list.",
  ],
  [
    "Question relevance",
    p.relevance,
    c.relevant,
    c.questions,
    "Questions linked to an annotated gap or unresolved fact. Other questions may still be useful.",
  ],
] as const;
export default function Evaluation() {
  return (
    <main className="wrap report" id="main">
      <div className="kicker">Evaluation · {rules.date} · Rules only</div>
      <h1>
        How accurate was the <em>first run?</em>
      </h1>
      <p className="lede">
        We labelled {rules.n} synthetic requests across eight categories before
        testing. All {c.offsets} quotes matched the source, but the engine
        accepted two conflicting counts and a colour preference.
      </p>
      <dl className="score-strip">
        {[
          ["Precision", p.precision + "%"],
          ["Recall", p.recall + "%"],
          ["F1 score", p.f1 + "%"],
          ["Unsupported claims", c.unsupported + " / " + c.confirmed],
        ].map(([key, value]) => (
          <div key={key}>
            <dt>{key}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      <section>
        <aside>
          <span className="report-index">01 / First run</span>
          <h2>Evidence &amp; scope</h2>
          <p>
            Targets were at least 80% recall, exact quotes and zero unsupported
            confirmations.
          </p>
        </aside>
        <div>
          <p>
            <strong>
              {c.invalid} of {c.checklist} tasks were invalid.
            </strong>{" "}
            A separate finding combined a preview and its deadline. We counted
            it as unmatched and excluded it from the unsupported count.
          </p>
          <details className="breakdown">
            <summary>
              Inspect all {measures.length} measures and scoring rules
            </summary>
            <div className="metrics">
              {measures.map(([label, value, n, d, definition]) => (
                <details key={label}>
                  <summary>
                    <span>{label}</span>
                    <span>
                      {n} / {d}
                    </span>
                    <b>{value}%</b>
                    <meter aria-label={label} min="0" max="100" value={value} />
                  </summary>
                  <p>{definition}</p>
                </details>
              ))}
            </div>
            <p>
              Each finding must cover one distinctive source anchor at its
              labelled position. Shorter spans match first. Duplicate, ambiguous
              or unmatched findings receive no credit. Median latency was{" "}
              {rules.median_ms} ms and p95 was {rules.p95_ms} ms across one
              in-process API pass, including validation.
            </p>
          </details>
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">02 / Regression</span>
          <h2>Where rules fall short</h2>
          <p>
            All four sets have now been inspected. Counts below use rules only.
            These are team-authored synthetic examples, with no independent
            external validation.
          </p>
        </aside>
        <div>
          <h3>What changed?</h3>
          <p>
            The first run accepted both three and five illustrations. Count
            disagreements now require a human choice. The colour preference
            remains open. The combined preview and date still miss two labels.
          </p>
          <table>
            <caption>Inspected cases · matches, questions and safety</caption>
            <thead>
              <tr>
                <th>Set</th>
                <th>Recall</th>
                <th>Relevant</th>
                <th>Invalid tasks</th>
              </tr>
            </thead>
            <tbody>
              {(
                [
                  ["Lock replay", replay],
                  ["Judge", audit],
                  ["Holdout", releaseReplay],
                  ["Dev", releaseDevelopment],
                ] as const
              ).map(([name, set]) => (
                <tr key={name}>
                  <th>
                    {name} · {set.n}
                  </th>
                  <td>
                    {set.counts.tp}/{set.counts.expected}
                  </td>
                  <td>
                    {set.counts.relevant}/{set.counts.questions}
                  </td>
                  <td>
                    {set.counts.invalid}/{set.counts.checklist}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p>
            The lock replay found {replay.counts.detected}/
            {replay.counts.conflicts} conflict pairs with{" "}
            {replay.counts.unsupported}/{replay.counts.confirmed} aligned
            confirmations flagged. Questions reached {replay.counts.asked_gaps}/
            {replay.counts.gaps} annotated gaps. The judge set reached{" "}
            {audit.counts.asked_gaps}/{audit.counts.gaps}. Judge anchors were
            added after inspection.
          </p>
          <details>
            <summary>Historical holdout · first run and earlier repair</summary>
            <p>
              The initial {holdout.n} cases scored {h.tp}/{h.expected} recall,{" "}
              {h.unsupported}/{h.confirmed} unsupported and {h.invalid}/
              {h.checklist} invalid tasks. The first repair achieved{" "}
              {corrected.percent.recall}% recall with{" "}
              {corrected.counts.relevant}/{corrected.counts.questions} relevant
              questions. The current holdout replay still extracts one redundant
              platform.
            </p>
          </details>
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">03 / Opt-in review</span>
          <h2>What did AI change?</h2>
          <p>Groq · openai/gpt-oss-120b</p>
        </aside>
        <div>
          <h3>Three paired requests</h3>
          <p>
            All three reviews passed validation. Rules and assisted mode each
            matched 13/13 labels with identical drafts. Median engine time rose
            from 1.14 ms to 1,704.79 ms. This small check provides no evidence
            of better extraction.
          </p>
          <p>
            Previously five structured responses failed review and a sixth hit a
            quota limit. All {optIn.n} fell back to rules. Median API latency
            was {optIn.median_ms} ms versus {paired.median_ms} ms without AI.
            Exact historical rejection reasons were unavailable.
          </p>
        </div>
      </section>
      <section id="semantic" aria-labelledby="semantic-heading">
        <aside>
          <span className="report-index">04 / Semantic review</span>
          <h2 id="semantic-heading">DeepEval</h2>
          <p>{semantic.model} · Groq</p>
          <p>
            Custom G-Eval · {semantic.calls} calls ·{" "}
            {semantic.tokens.toLocaleString("en-US")} tokens
          </p>
        </aside>
        <div>
          <h3>Did the brief preserve intent?</h3>
          <p>
            We scored the same three requests separately in each mode. Six more
            rules-only cases tested withdrawals, changing deadlines, conditions
            and conflicting quantities.
          </p>
          <table className="semantic-table">
            <caption>
              One score per batch · Pass at {semantic.threshold.toFixed(2)} or
              higher
            </caption>
            <thead>
              <tr>
                <th scope="col">Criterion</th>
                <th scope="col">
                  Rules
                  <br />n = 3
                </th>
                <th scope="col">
                  AI-assisted
                  <br />n = 3
                </th>
                <th scope="col">
                  Challenge
                  <br />n = 6
                </th>
              </tr>
            </thead>
            <tbody>
              {semantic.metrics.map((metric) => (
                <tr key={metric.name}>
                  <th scope="row">{metric.name}</th>
                  {(["rules", "ai_assisted", "challenge"] as const).map(
                    (key) => (
                      <td data-pass={metric[key].passed} key={key}>
                        {metric[key].score.toFixed(2)}
                        <small>{metric[key].passed ? "Pass" : "Fail"}</small>
                      </td>
                    ),
                  )}
                </tr>
              ))}
            </tbody>
          </table>
          <p>{semantic.finding}</p>
          <details className="semantic-details">
            <summary>Review the judge’s reasoning and usage</summary>
            {semantic.metrics.map((metric) => (
              <div key={metric.name}>
                <h3>{metric.name}</h3>
                {(["rules", "ai_assisted", "challenge"] as const).map(
                  (key, i) => {
                    const result = metric[key];
                    return (
                      <p key={key}>
                        <strong>
                          {["Rules", "AI-assisted", "Challenge"][i]}
                        </strong>{" "}
                        · {result.prompt + result.completion} tokens ·{" "}
                        {result.seconds.toFixed(2)} s<br />
                        {result.reason}
                      </p>
                    );
                  },
                )}
              </div>
            ))}
          </details>
          <p>
            These nine synthetic requests were previously inspected. The paired
            briefs, tasks and conflict notices were identical. The same model
            reviewed its own assisted work, so scoring may be biased. No AI
            advantage is established.
          </p>
          <p>
            DeepEval assesses draft quality after generation. The Evidence Gate
            checks support for confirmations during analysis. A high batch score
            cannot certify every claim.
          </p>
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">05 / Inspection</span>
          <h2>What we found</h2>
        </aside>
        <div>
          <h3>A contradiction caught</h3>
          <blockquote>
            “Create three posters. We require five posters.”
          </blockquote>
          <p>
            After a quantity-rule fix, both counts stayed unresolved and neither
            entered the checklist.
          </p>
          <h3>Which questions mattered?</h3>
          <p>
            The original development run matched {baseline.counts.tp}/
            {baseline.counts.expected} requirements. The current rules recognize
            explicit audience instructions. One campaign heading still needs
            manual review.
          </p>
          <p>
            Questions linked to annotated decisions increased from{" "}
            {baseline.counts.relevant}/{baseline.counts.questions} on the
            original development run to {releaseDevelopment.counts.relevant}/
            {releaseDevelopment.counts.questions} on that same set. Conflicts
            come first. A useful prompt may still fall outside the labels.
          </p>
          <h3>Software checks</h3>
          <p>
            See the repository’s progress log for dated backend, frontend and
            production browser runs. These checks cover behavior and security.
            They do not measure extraction quality or user satisfaction.
          </p>
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">06 / Usability</span>
          <h2>Human research pending</h2>
        </aside>
        <div>
          <p>
            We plan paired manual and assisted tasks with 5–8 consenting
            participants. We’ll report completion, time, ease, clarity and
            confidence alongside problems and suggestions.
          </p>
          <p>
            No participant feedback or time savings have been recorded. The
            small English-language development set cannot predict accuracy on
            new projects.
          </p>
          <Link href="/workspace">
            Open workspace <ArrowRight size={17} />
          </Link>
        </div>
      </section>
    </main>
  );
}
