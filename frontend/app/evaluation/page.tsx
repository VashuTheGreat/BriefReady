import { Clock3, FlaskConical, UsersRound, ScanText } from "lucide-react";
export const metadata = { title: "Evaluation" };
const methods = [
  [
    "Exact quotes",
    "Count verbatim quotations among all source-backed confirmed and unclear items. Missing quotes count as errors.",
  ],
  [
    "Source offsets",
    "Compare each highlighted slice with the annotated occurrence, including repeated text and emoji.",
  ],
  [
    "Requirement recall",
    "Divide correctly matched explicit requirements by all annotated explicit requirements. Count each match once.",
  ],
  [
    "Unsupported claims",
    "Count confirmed claims that the message does not support. A matching quote alone cannot establish meaning.",
  ],
  [
    "Preparation time",
    "Compare median minutes to a reviewed brief with and without assistance, including corrections.",
  ],
];
const cases = [
  [
    "Negative scope",
    "Build a website without authentication.",
    "Keep authentication excluded.",
  ],
  [
    "Conditional scope",
    "Add tracking if the budget permits.",
    "Keep tracking off the mandatory checklist.",
  ],
  [
    "Conflicting dates",
    "Deliver in 7 days. The deadline is 30 days.",
    "Flag both dates and ask which applies.",
  ],
  [
    "Vague wording",
    "Make the campaign modern and engaging.",
    "Ask for examples and measurable goals.",
  ],
  [
    "Multiline text",
    "🚀 Launch day!\nWrite a café newsletter.",
    "Highlight the exact phrase after the emoji and newline.",
  ],
];
export default function Evaluation() {
  return (
    <main id="main" className="wrap evaluation">
      <div className="eyebrow">
        <FlaskConical size={15} />
        Evaluation plan
      </div>
      <h1>How we measure quality</h1>
      <p className="lede">
        Can each decision be traced to the client’s words? We’ll check the
        evidence, missed requirements and time needed to prepare a brief.
      </p>
      <div className="note flex items-start gap-3">
        <Clock3 size={19} />
        <div>
          <strong>Results pending</strong>
          <p>
            The workspace examples are synthetic. No extraction scores, time
            savings or professional findings are available yet.
          </p>
        </div>
      </div>
      <section>
        <h2 className="with-icon">
          <ScanText />
          Evidence and coverage
        </h2>
        <p>
          We plan to label 12–20 requests across all eight project categories.
          Reviewers will annotate scope, exact quotes, gaps and contradictions
          before comparing results. Where feasible, two reviewers will check a
          subset independently.
        </p>
        <dl>
          {methods.map(([title, description]) => (
            <div key={title}>
              <dt>{title}</dt>
              <dd>{description}</dd>
              <dd>Pending</dd>
            </div>
          ))}
        </dl>
      </section>
      <section>
        <h2>Planned test scenarios</h2>
        <p>Expand an example to see the expected behavior.</p>
        {cases.map(([title, example, expected]) => (
          <details key={title}>
            <summary>{title}</summary>
            <blockquote className="whitespace-pre-line my-2">
              “{example}”
            </blockquote>
            <p>{expected}</p>
          </details>
        ))}
      </section>
      <section>
        <h2 className="with-icon">
          <UsersRound />
          Professional interviews
        </h2>
        <p>
          We aim to recruit 5–8 consenting designers, developers and project
          managers. We’ll ask about scope disputes and evidence review, then
          compare paired tasks in alternating order. Participation is voluntary.
          Notes will be anonymized and recordings require separate permission.
        </p>
      </section>
      <section>
        <h2>Limitations and reporting</h2>
        <p>
          A small sample cannot represent every project type. We’ll report the
          number of completed tasks, category gaps, reviewer disagreements,
          failures and recruitment shortfalls. Interface and schema checks do
          not measure extraction quality.
        </p>
      </section>
    </main>
  );
}
