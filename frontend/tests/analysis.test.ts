import test from "node:test";
import assert from "node:assert/strict";
import {
  categories,
  eligible,
  requestSchema,
  responseSchema,
  span,
} from "../lib/contract";
import { examples } from "./fixtures";
import { reviewedBrief, decision } from "../lib/review";
import { analyze } from "../lib/api";
const [cafe, mobile, launch] = examples;
test("Exact source and strict consent with all eight categories", () => {
  assert.equal(Object.keys(categories).length, 8);
  const client_message = " \r\n 🚀 Café ";
  for (const project_category of Object.keys(categories)) {
    assert.deepEqual(
      requestSchema.parse({ client_message, project_category }),
      { client_message, project_category, ai_consent: false },
    );
  }
  assert.throws(() =>
    requestSchema.parse({ client_message, ai_consent: "true" }),
  );
  assert.throws(() =>
    requestSchema.parse({ client_message, session_id: "v1" }),
  );
});
test("Unicode code-point length and whitespace validation", () => {
  requestSchema.parse({ client_message: "🚀".repeat(20000) });
  for (const client_message of ["", "   ", "🚀".repeat(20001)])
    assert.throws(() => requestSchema.parse({ client_message }));
});
test("Multiline emoji, combining marks and repeated quotes", () => {
  const original = " 🚀\r\nCafe\u0301 Café Café";
  const row = {
    ...launch.requirements[0],
    start_offset: 15,
    end_offset: 19,
    source_quote: "Café",
  };
  assert.deepEqual(span(original, row), [
    " 🚀\r\nCafe\u0301 Café ",
    "Café",
    "",
  ]);
  assert.equal(span(original, { ...row, end_offset: 20 }), null);
  assert.equal(span(original, { ...row, source_quote: "Cafe" }), null);
});
test("Every example has matching source or null evidence", () => {
  for (const data of examples) {
    for (const r of data.requirements) {
      if (r.status === "missing") assert.equal(r.source_quote, null);
      else assert.equal(span(data.original_text, r)?.[1], r.source_quote);
    }
    assert.equal(
      reviewedBrief(data.project_summary.title, data.requirements, ""),
      data.draft_brief,
    );
  }
});
test("Human edits do not retain source evidence or promote optional scope", () => {
  for (const scope of ["conditional", "optional", "excluded"] as const) {
    const r = decision("new", "Auth", scope, cafe.requirements[0]);
    assert.equal(eligible(r), false);
    assert.equal(r.source_quote, null);
    assert.equal(r.provenance, "human");
  }
});
test("Reject fabricated evidence, invalid conflict status and unsafe checklists", () => {
  const bad = structuredClone(cafe);
  bad.requirements.at(-1)!.source_quote = "made up";
  assert.throws(() => responseSchema.parse(bad));
  const conflict = structuredClone(mobile);
  conflict.conflicts[0].requirement_ids[0] = conflict.requirements[0].id;
  assert.throws(() => responseSchema.parse(conflict));
  assert.throws(() =>
    responseSchema.parse({
      ...cafe,
      deliverables_checklist: [cafe.requirements.at(-1)!.id],
    }),
  );
});
test("v2 client preserves exact original, rejects mismatches and unsolicited AI", async (t) => {
  let result = cafe;
  t.mock.method(
    globalThis,
    "fetch",
    async (path: string, options: RequestInit) => {
      assert.equal(path, "/api/v2/analyze");
      assert.equal(JSON.parse(String(options.body)).ai_consent, false);
      return Response.json(result);
    },
  );
  const request = { client_message: cafe.original_text };
  assert.deepEqual(await analyze(request), cafe);
  result = mobile;
  await assert.rejects(analyze(request));
  result = { ...cafe, processing_mode: "ai_assisted" };
  await assert.rejects(analyze(request));
});
test("Review separates human choices, constraints, questions and exclusions", () => {
  const draft = reviewedBrief(
    "Design",
    [
      decision("x", "No icons", "excluded"),
      decision("y", "Animation", "optional"),
      decision("z", "Extra pages", "conditional"),
      decision("a", "Logo", "required"),
      decision("b", "Friday", "required", {
        ...cafe.requirements[0],
        category: "timeline",
      }),
    ],
    "Which format?",
  );
  assert.match(
    draft,
    /Confirmed scope\n- Logo \(human decision\)\n\nSchedule\n- Friday/,
  );
  assert.match(draft, /Excluded scope\n- No icons/);
  assert.match(draft, /Optional scope\n- Animation/);
  assert.match(draft, /Conditional scope\n- Extra pages/);
  assert.match(draft, /Client questions\nWhich format/);
});

test("Source constraints cannot enter the automatic deliverables checklist", () => {
  for (const category of [
    "constraint",
    "non_functional",
    "responsibility",
    "budget",
    "timeline",
    "platform",
    "other",
  ] as const) {
    const data = structuredClone(cafe);
    const row = data.requirements[0];
    row.category = category;
    assert.equal(eligible(row), false);
    assert.throws(() => responseSchema.parse(data));
    assert.equal(
      eligible(decision(row.id, "Approved task", "required", row)),
      true,
    );
  }
});
