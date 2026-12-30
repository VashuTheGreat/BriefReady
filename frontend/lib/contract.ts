import { z } from "zod";

export const categories = {
  website_and_web_application: "Website & web application",
  mobile_application: "Mobile application",
  general_software_or_internal_tool: "Software or internal tool",
  dashboard_and_data_product: "Dashboard & data product",
  ui_ux_or_graphic_design: "UI/UX or graphic design",
  marketing_and_content_work: "Marketing & content",
  business_or_operational_project: "Business or operations",
  other: "Other / custom project",
};
export type Category = keyof typeof categories;
export const limit = 20000;
export const lengthOf = (s: string) => Array.from(s).length;
const text = z.string().regex(/\S/);
const message = text.refine((s) => lengthOf(s) <= limit);
export const requestSchema = z.strictObject({
  client_message: message,
  project_category: z
    .string()
    .refine((s) => lengthOf(s) > 0 && lengthOf(s) <= 100)
    .transform((s) => s.trim() || "other")
    .default("other"),
  ai_consent: z.boolean().default(false),
});
const priority = z.enum(["high", "medium", "low"]);
const requirement = z.strictObject({
  id: text,
  category: z.enum([
    "functional",
    "non_functional",
    "timeline",
    "budget",
    "constraint",
    "integration",
    "platform",
    "responsibility",
    "other",
  ]),
  status: z.enum(["confirmed", "unclear", "missing"]),
  statement: text,
  source_quote: text.nullable(),
  start_offset: z.int().nonnegative().nullable(),
  end_offset: z.int().nonnegative().nullable(),
  clarification_question: text.nullable(),
  priority,
  scope_qualifier: z.enum([
    "required",
    "excluded",
    "optional",
    "conditional",
    "unknown",
  ]),
  provenance: z.enum(["source", "gap", "human"]),
});
export type Requirement = z.infer<typeof requirement>;
export type AnalysisRequest = z.input<typeof requestSchema>;
export const eligible = (r: Requirement) =>
  r.status === "confirmed" &&
  r.scope_qualifier === "required" &&
  (r.provenance === "human" ||
    r.category === "functional" ||
    r.category === "integration");
export function span(source: string, r: Requirement) {
  const { start_offset: a, end_offset: b, source_quote: q } = r;
  if (
    r.provenance !== "source" ||
    a === null ||
    b === null ||
    !q ||
    a < 0 ||
    a >= b
  )
    return null;
  const points = Array.from(source);
  if (b > points.length || points.slice(a, b).join("") !== q) return null;
  return [points.slice(0, a).join(""), q, points.slice(b).join("")] as const;
}
const ranks = { high: 0, medium: 1, low: 2 };
export const responseSchema = z
  .strictObject({
    analysis_id: text,
    original_text: message,
    processing_mode: z.enum(["rules", "ai_assisted", "rules_fallback"]),
    project_summary: z.object({
      category: z.enum(Object.keys(categories) as Category[]),
      title: z.string(),
      description: z.string(),
      objectives: z.array(z.string()).default([]),
      target_audience: z.string().nullable().default(null),
      timeline: z.string().nullable().default(null),
      budget: z.string().nullable().default(null),
    }),
    requirements: z.array(requirement),
    conflicts: z.array(
      z.strictObject({
        requirement_ids: z.array(text).min(2),
        explanation: text,
      }),
    ),
    clarification_questions: z
      .array(
        z.strictObject({
          requirement_ids: z.array(text).min(1),
          question: text,
          priority,
        }),
      )
      .max(5),
    deliverables_checklist: z.array(text),
    draft_brief: text,
    warnings: z.array(text),
    elapsed_ms: z.number().nonnegative(),
  })
  .refine((data) => {
    const rows = new Map(data.requirements.map((r) => [r.id, r]));
    if (rows.size !== data.requirements.length) return false;
    for (const r of rows.values()) {
      if (
        (r.status === "missing") !== (r.provenance === "gap") ||
        (r.status === "confirmed" && r.scope_qualifier === "unknown")
      )
        return false;
      if (
        r.provenance === "source"
          ? !span(data.original_text, r)
          : [r.source_quote, r.start_offset, r.end_offset].some(
              (v) => v !== null,
            )
      )
        return false;
    }
    const unique = (ids: string[]) =>
      ids.length === new Set(ids).size && ids.every((id) => rows.has(id));
    const list = data.deliverables_checklist;
    return (
      unique(list) &&
      list.every((id) => eligible(rows.get(id)!)) &&
      data.conflicts.every(
        (c) =>
          unique(c.requirement_ids) &&
          c.requirement_ids.every((id) => rows.get(id)?.status === "unclear"),
      ) &&
      data.clarification_questions.every(
        (q, i, qs) =>
          unique(q.requirement_ids) &&
          (!i || ranks[q.priority] >= ranks[qs[i - 1].priority]),
      )
    );
  }, "Invalid evidence, scope or references");
export type Analysis = z.output<typeof responseSchema>;
export type Question = Analysis["clarification_questions"][number];
