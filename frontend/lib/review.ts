import { type Requirement } from "./contract";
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

export function briefStatement(r: Requirement) {
  return r.provenance === "source"
    ? r.statement.replace(/[ \t]*[\r\n]+[ \t]*/g, " ")
    : r.statement;
}

export function scopeKey(r: Requirement) {
  return r.statement
    .toLowerCase()
    .replace(
      /^(?:(?:we need|add|include|create) )?(?:the |an? )?(.+?)(?: is (?:needed|required))?$/,
      "$1",
    );
}

export function reviewedBrief(
  title: string,
  rows: Requirement[],
  questions: string,
) {
  const sections = new Map<string, Set<string>>();
  const labels: Partial<Record<Requirement["category"], string>> = {
    timeline: "Schedule",
    budget: "Budget",
    constraint: "Constraints",
    non_functional: "Constraints",
    platform: "Constraints",
    responsibility: "Responsibilities",
  };
  const seen = new Set<string>();
  for (const r of rows) {
    const heading =
      r.status !== "confirmed"
        ? "Open decisions — To be confirmed"
        : r.scope_qualifier !== "required"
          ? (
              {
                excluded: "Excluded scope",
                conditional: "Conditional scope",
                optional: "Optional scope",
                unknown: "Open decisions",
              } as const
            )[r.scope_qualifier]
          : (labels[r.category] ?? "Confirmed scope");
    if (heading === "Confirmed scope") {
      if (seen.has(scopeKey(r))) continue;
      seen.add(scopeKey(r));
    }
    if (!sections.has(heading)) sections.set(heading, new Set());
    sections
      .get(heading)!
      .add(
        "- " +
          briefStatement(r) +
          (r.provenance === "human" ? " (human decision)" : ""),
      );
  }
  const blocks = ["Project overview — " + title];
  for (const name of [
    "Confirmed scope",
    "Constraints",
    "Responsibilities",
    "Schedule",
    "Budget",
    "Excluded scope",
    "Optional scope",
    "Conditional scope",
    "Open decisions — To be confirmed",
  ]) {
    const lines = sections.get(name);
    if (lines || name === "Confirmed scope")
      blocks.push(
        name + "\n" + (lines ? [...lines].join("\n") : "To be confirmed"),
      );
  }
  if (questions.trim()) blocks.push("Client questions\n" + questions);
  return blocks.join("\n\n");
}
