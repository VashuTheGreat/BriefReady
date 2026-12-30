import {
  type Category,
  type Requirement,
  type Analysis,
  responseSchema,
  lengthOf,
  eligible,
} from "../lib/contract";
import { reviewedBrief } from "../lib/review";

type Label = [string, string | null, string?, Requirement["category"]?];
function example(
  key: string,
  title: string,
  category: Category,
  source: string,
  labels: Label[],
  conflict?: string,
): Analysis {
  const requirements = labels.map(
    ([statement, quote, question, kind], i): Requirement => {
      const index = quote === null ? -1 : source.indexOf(quote);
      const start = index < 0 ? null : lengthOf(source.slice(0, index));
      return {
        id: key + "-" + i,
        statement,
        category: kind ?? "functional",
        status: quote === null ? "missing" : question ? "unclear" : "confirmed",
        source_quote: quote,
        start_offset: start,
        end_offset: start === null ? null : start + lengthOf(quote!),
        priority: question && kind === "non_functional" ? "medium" : "high",
        clarification_question: question ?? null,
        scope_qualifier: question ? "unknown" : "required",
        provenance: quote === null ? "gap" : "source",
      };
    },
  );
  const dates = requirements
    .filter((r) => r.category === "timeline")
    .map((r) => r.id);
  const questions = requirements
    .flatMap((r) =>
      r.clarification_question &&
      (!conflict || !dates.includes(r.id) || r.id === dates[0])
        ? [
            {
              requirement_ids:
                conflict && dates.includes(r.id) ? dates : [r.id],
              question: r.clarification_question,
              priority: r.priority,
            },
          ]
        : [],
    )
    .sort(
      (a, b) => Number(b.priority === "high") - Number(a.priority === "high"),
    );
  return responseSchema.parse({
    analysis_id: "synthetic-" + key,
    original_text: source,
    processing_mode: "rules",
    elapsed_ms: 0,
    warnings: ["Synthetic example. No live analysis."],
    project_summary: {
      category,
      title,
      description: requirements[0].statement,
    },
    requirements,
    conflicts: conflict
      ? [{ requirement_ids: dates, explanation: conflict }]
      : [],
    clarification_questions: questions,
    deliverables_checklist: requirements
      .filter((r) => eligible(r) && r.category !== "responsibility")
      .map((r) => r.id),
    draft_brief: reviewedBrief(title, requirements, ""),
  });
}
const when = "Which deadline should we plan for, 7 or 30 days?";
export const examples = [
  example(
    "cafe",
    "Café website",
    "website_and_web_application",
    "We need a website for our café with an online menu. We’d love a modern look and need it ASAP.\n\nPlease include a contact form. We’ll send you the photos.",
    [
      ["Build a website for the café", "website for our café"],
      ["Include an online menu", "online menu"],
      ["Add a contact form", "contact form"],
      [
        "The client supplies photos",
        "We’ll send you the photos.",
        undefined,
        "responsibility",
      ],
      [
        "Visual direction",
        "modern look",
        "Which sites capture the look you want?",
        "non_functional",
      ],
      [
        "Launch date",
        "ASAP",
        "When does the site need to go live?",
        "timeline",
      ],
      [
        "Project budget",
        null,
        "What budget range should we work within?",
        "budget",
      ],
    ],
  ),
  example(
    "mobile",
    "Food delivery app",
    "mobile_application",
    "Build an Android food delivery app with live order tracking.\nDeliver within 7 days. The deadline is 30 days.",
    [
      ["Build an Android food delivery app", "Android food delivery app"],
      ["Show live order tracking", "live order tracking"],
      ["Delivery within 7 days", "within 7 days", when, "timeline"],
      ["30-day deadline", "deadline is 30 days", when, "timeline"],
      ["Delivery area", null, "Which areas will the service cover?"],
    ],
    "The request gives two deadlines for delivery. Confirm one with the client.",
  ),
  example(
    "launch",
    "Product launch",
    "marketing_and_content_work",
    "🚀 We’re launching Café Luna.\nPlease write a launch email and three social posts. Keep it playful.",
    [
      ["Write a launch email", "launch email"],
      ["Write three social posts", "three social posts"],
      [
        "Brand voice",
        "playful",
        "Which brands match the tone you want?",
        "non_functional",
      ],
      ["Campaign audience", null, "Who should this campaign reach?", "other"],
    ],
  ),
];
