import Link from "next/link";
import { ArrowRight } from "lucide-react";
import data from "@/lib/evaluation-results.json";
export const metadata = { title: "Evaluation" };
const {
  developmentPostCorrection: rules,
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
      <div className="kicker">
        Evaluation · {data.date} · Dataset {data.version}
      </div>
      <h1>
        How closely does the brief <br />
        follow the <em>source?</em>
      </h1>
      <p className="lede">
        Our team labelled {rules.n} synthetic development requests and{" "}
        {holdout.n} separate holdout requests across all eight categories. The
        development results below include tuning. On the first holdout run,
        recall fell to {holdout.percent.recall}%, below our 80% target.
      </p>
      <dl className="score-strip">
        {[
          ["Precision", p.precision + "%"],
          ["Recall", p.recall + "%"],
          ["F1 score", p.f1 + "%"],
          ["Unsupported", c.unsupported + " / " + c.confirmed],
        ].map(([key, value]) => (
          <div key={key}>
            <dt>{key}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      <section>
        <aside>
          <span className="report-index">01 / Development set</span>
          <h2>Evidence &amp; scope</h2>
          <p>
            Targets were at least 80% recall, exact quotes and zero unsupported
            confirmations.
          </p>
        </aside>
        <div>
          <p>
            All {c.confirmed} confirmations had labelled support. All{" "}
            {c.checklist} checklist entries matched required, confirmed items.
            The F1 score balances precision and recall.
          </p>
          <div className="metrics">
            {measures.map(([label, value, n, d, definition]) => (
              <details key={label}>
                <summary>
                  <span>{label}</span>
                  <span>
                    {n} / {d}
                  </span>
                  <b>{value}%</b>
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
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">02 / Original holdout</span>
          <h2>Where rules fall short</h2>
          <p>
            First run on {holdout.n} new synthetic requests. Labels were frozen
            before scoring. Our team authored both sets. External validation is
            pending.
          </p>
        </aside>
        <div>
          <p>
            This table preserves the first results, before we used the failures
            to correct the engine. Both runs use the same scoring rules.
          </p>
          <table>
            <caption>First run · rules only</caption>
            <thead>
              <tr>
                <th>Measure</th>
                <th>Count</th>
                <th>Rate</th>
              </tr>
            </thead>
            <tbody>
              {[
                ["Precision", h.tp, h.predicted, holdout.percent.precision],
                ["Recall", h.tp, h.expected, holdout.percent.recall],
                ["F1", 2 * h.tp, h.expected + h.predicted, holdout.percent.f1],
                ["Exact quotes", h.quotes, h.predicted, holdout.percent.quote],
                [
                  "Valid offsets",
                  h.offsets,
                  h.predicted,
                  holdout.percent.offset,
                ],
                [
                  "Aligned spans",
                  h.aligned,
                  h.predicted,
                  holdout.percent.aligned_offset,
                ],
                [
                  "Scope qualifiers",
                  h.scope,
                  h.aligned,
                  holdout.percent.qualifier,
                ],
                [
                  "Unsupported",
                  h.unsupported,
                  h.confirmed,
                  holdout.percent.unsupported_rate,
                ],
                [
                  "Invalid tasks",
                  h.invalid,
                  h.checklist,
                  Number(((100 * h.invalid) / h.checklist).toFixed(2)),
                ],
                [
                  "Conflict precision",
                  h.detected,
                  h.flagged,
                  holdout.percent.conflict_precision,
                ],
                [
                  "Conflict recall",
                  h.detected,
                  h.conflicts,
                  holdout.percent.conflict_recall,
                ],
                ["Critical gaps", h.covered, h.gaps, holdout.percent.missing],
                [
                  "Question relevance",
                  h.relevant,
                  h.questions,
                  holdout.percent.relevance,
                ],
              ].map(([label, n, d, value]) => (
                <tr key={label}>
                  <th>{label}</th>
                  <td>
                    {n}/{d}
                  </td>
                  <td>{value}%</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p>
            “Make the voice friendly” became a mandatory task despite its
            subjective wording. Two further confirmations needed manual review.
            One combined a website and archive in one span. The other repeated a
            platform already covered by the app request.
          </p>
          <h3>Post-correction · previously inspected cases</h3>
          <p>
            We left the tone open for clarification and split the website and
            archive into separate tasks. On the same {corrected.n} cases the
            rubric flagged {corrected.counts.unsupported}/
            {corrected.counts.confirmed} unsupported confirmations and{" "}
            {corrected.counts.invalid}/{corrected.counts.checklist} invalid
            tasks. The extra platform finding still needs review.
          </p>
          <p>
            Precision was {corrected.percent.precision}%, recall{" "}
            {corrected.percent.recall}% and F1 {corrected.percent.f1}%. These
            results measure regression on known examples. Independent validation
            of the correction is pending.
          </p>
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">03 / Opt-in review</span>
          <h2>When AI fell back</h2>
          <p>{data.model}</p>
        </aside>
        <div>
          <p>
            In the earlier benchmark we selected eight cases in advance. Five
            structured returns failed review. Groq rate-limited the sixth
            request (HTTP 429), so we stopped. All six used rules fallback. No
            AI-assisted accuracy estimate is available.
          </p>
          <table>
            <caption>Same six requests · {data.attempted.join(", ")}</caption>
            <thead>
              <tr>
                <th>Measure</th>
                <th>Rules</th>
                <th>Fallback</th>
              </tr>
            </thead>
            <tbody>
              {(["precision", "recall", "f1"] as const).map((k) => (
                <tr key={k}>
                  <th>{k === "f1" ? "F1" : k}</th>
                  <td>{paired.percent[k]}%</td>
                  <td>{optIn.percent[k]}%</td>
                </tr>
              ))}
              <tr>
                <th>Median</th>
                <td>{paired.median_ms} ms</td>
                <td>{optIn.median_ms} ms</td>
              </tr>
              <tr>
                <th>p95</th>
                <td>{paired.p95_ms} ms</td>
                <td>{optIn.p95_ms} ms</td>
              </tr>
            </tbody>
          </table>
          <p>
            The comparison uses the original rules on those six cases. Fallback
            includes provider wait time. New review checks were tested with
            mocks only. These results cannot establish an AI advantage.
          </p>
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">04 / Inspection</span>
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
            Questions tied to labelled decisions rose from{" "}
            {baseline.counts.relevant}/{baseline.counts.questions} (
            {baseline.percent.relevance}%) to {c.relevant}/{c.questions} (
            {p.relevance}%). We removed redundant prompts and made handoff
            checks more specific. A useful question can still fall outside the
            labelled topics.
          </p>
          <h3>Software checks</h3>
          <p>
            59 backend, 13 frontend and 28 browser tests passed during release
            verification. These checks cover behavior and security. They do not
            measure extraction quality or user satisfaction.
          </p>
        </div>
      </section>
      <section>
        <aside>
          <span className="report-index">05 / Usability</span>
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
