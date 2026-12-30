import { eligible, type Requirement, type Question } from "./contract";
export type AnswerDraft = { question: Question; answer: string };
export function compose(rows: Requirement[]) {
  const confirmed = rows.filter((r) => r.status === "confirmed");
  const pending = rows.filter((r) => r.status !== "confirmed");
  const lines = (items: Requirement[]) =>
    items
      .map(
        (r) =>
          "• " +
          (eligible(r)
            ? ""
            : r.status === "confirmed"
              ? r.scope_qualifier.toUpperCase() + " — "
              : "") +
          r.statement +
          (r.provenance === "human" ? " (human decision)" : ""),
      )
      .join("\n");
  return [
    "PROJECT BRIEF",
    "Confirmed scope",
    lines(confirmed) || "To be confirmed",
    ...(pending.length ? ["To be confirmed", lines(pending)] : []),
  ].join("\n\n");
}
export function decision(
  id: string,
  statement: string,
  scope: Requirement["scope_qualifier"],
  base?: Requirement,
): Requirement {
  return {
    id,
    category: base?.category ?? "functional",
    status: "confirmed",
    statement: statement.trim(),
    priority: base?.priority ?? "medium",
    clarification_question: null,
    scope_qualifier: scope,
    provenance: "human",
    source_quote: null,
    start_offset: null,
    end_offset: null,
  };
}
