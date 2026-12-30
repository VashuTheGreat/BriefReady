import { DocumentText, PrintBrand } from "./document";
import { RequirementList } from "./requirement-list";
import { useState, useRef } from "react";
import {
  ArrowRight as ArrowRightIcon,
  AlertTriangle,
  ClipboardList,
  CircleHelp,
  FileText,
  MessageSquareText,
  Plus,
  Printer,
  ScanText,
} from "lucide-react";
import {
  categories,
  eligible,
  span,
  type Analysis,
  type Question,
  type Requirement,
} from "@/lib/contract";
import { Steps } from "./steps";
import { Clarification } from "./clarification";
import { briefStatement, reviewedBrief, scopeKey } from "@/lib/review";
import { Button } from "./ui/button";
import { Checkbox } from "./ui/checkbox";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "./ui/tabs";
import { CopyAction, DecisionEditor } from "./actions";

const impacts: Record<string, string> = {
  budget: "The budget determines which work fits the quote.",
  timeline: "The agreed date sets the delivery schedule.",
  platform: "Supported platforms determine what needs testing.",
  responsibility: "Clear ownership prevents delays at handoff.",
  constraint: "Agree on the conditions for signing off the work.",
  functional: "This decision affects what belongs in the estimate.",
  design: "A shared reference gives both sides a standard for review.",
};

export function Review({ analysis }: { analysis: Analysis }) {
  const source = analysis.original_text;
  const { category, title } = analysis.project_summary;
  const [rows, setRows] = useState(analysis.requirements);
  const [ids, setIds] = useState(analysis.deliverables_checklist);
  const [completed, setCompleted] = useState<string[]>([]);
  const [active, setActive] = useState<string | undefined>(rows[0]?.id);
  const [editor, setEditor] = useState<{
    item?: Requirement;
    question?: Question;
    answer?: string;
  } | null>(null);
  const [draft, setDraft] = useState<string | null>(null);
  const [stale, setStale] = useState(false);
  const [compared, setCompared] = useState(false);
  const [approved, setApproved] = useState(false);
  const [removed, setRemoved] = useState<string[]>([]);
  const [filter, setFilter] = useState("all");
  const [returnTo, setReturnTo] = useState<HTMLElement | null>(null);
  function invalidate() {
    setCompared(false);
    setApproved(false);
    setPrinted(false);
    if (draft !== null) setStale(true);
  }
  const [questions, setQuestions] = useState(analysis.clarification_questions);
  const [answers, setAnswers] = useState<
    { question: string; answer: string; ids: string[] }[]
  >([]);
  const [manual, setManual] = useState("");

  const [tab, setTab] = useState("requirements");
  const [preview, setPreview] = useState(false);
  const [printed, setPrinted] = useState(false);
  function navigate(next: string) {
    setTab(next);
    requestAnimationFrame(() => {
      const target = document.querySelector<HTMLElement>(
        ".results [role=tab][data-state=active]",
      );
      target?.focus({ preventScroll: true });
      target?.scrollIntoView({ block: "nearest" });
    });
  }
  const paper = useRef<HTMLDivElement>(null);
  const selected = active?.startsWith("archive:")
    ? analysis.requirements.find((r) => r.id === active.slice(8))
    : rows.find((r) => r.id === active);
  const archived = analysis.requirements.filter(
    (r) => r.source_quote && !rows.includes(r),
  );
  const evidence = selected && span(source, selected);
  const open = (id: string) =>
    rows.some((r) => r.id === id && r.status !== "confirmed");
  const conflicts = analysis.conflicts
    .map((c) => ({ ...c, requirement_ids: c.requirement_ids.filter(open) }))
    .filter((c) => c.requirement_ids.length >= 2);
  const checklist = rows.filter((r) => eligible(r) && ids.includes(r.id));
  const current = questions.filter((q) => q.requirement_ids.some(open));
  const questionText = [...current.map((q) => q.question), manual]
    .filter((s) => s.trim())
    .join("\n\n");
  const generated =
    rows === analysis.requirements &&
    questions === analysis.clarification_questions &&
    !manual
      ? analysis.draft_brief
      : reviewedBrief(title, rows, questionText);
  const brief = draft ?? generated;
  const taskText = checklist
    .map((r) => (completed.includes(r.id) ? "☑ " : "☐ ") + briefStatement(r))
    .join("\n");
  const shareText = brief + (taskText ? "\n\nDeliverables\n" + taskText : "");
  const normalize = (text: string) =>
    text
      .normalize("NFKC")
      .toLowerCase()
      .replace(/[\s\p{P}]+/gu, " ")
      .trim();
  const oldTerms =
    draft === null
      ? []
      : removed.filter(
          (term) =>
            !rows.some(
              (r) =>
                normalize(r.statement) === term &&
                r.scope_qualifier === "required" &&
                r.status === "confirmed",
            ) && (" " + normalize(brief) + " ").includes(" " + term + " "),
        );
  const ready = approved && !stale && !!brief.trim() && !oldTerms.length;
  const linked =
    editor?.question?.requirement_ids.filter(open) ??
    conflicts.find((c) => c.requirement_ids.includes(editor?.item?.id ?? ""))
      ?.requirement_ids ??
    [];
  function change(item: Requirement, keep: boolean, deliverable = false) {
    const replaced = new Set([item.id, ...(keep ? linked : [])]);
    const previous = rows.find((r) => r.id === item.id);
    if (previous && eligible(previous))
      for (const row of rows) {
        if (eligible(row) && scopeKey(row) === scopeKey(previous))
          replaced.add(row.id);
      }
    setRemoved((old) => [
      ...new Set([
        ...old,
        ...rows
          .filter(
            (r) =>
              replaced.has(r.id) &&
              r.status === "confirmed" &&
              r.scope_qualifier === "required",
          )
          .map((r) => normalize(r.statement))
          .filter(Boolean),
      ]),
    ]);
    if (keep && editor?.answer && editor.question)
      setAnswers((old) => [
        ...old,
        {
          question: editor.question!.question,
          answer: editor.answer!,
          ids: linked,
        },
      ]);
    setRows((old) => [
      ...old.filter((r) => !replaced.has(r.id)),
      ...(keep ? [item] : []),
    ]);
    setIds((old) => [
      ...old.filter((id) => !replaced.has(id)),
      ...(deliverable ? [item.id] : []),
    ]);
    setCompleted((old) => old.filter((id) => !replaced.has(id)));
    setEditor(null);
    setActive(keep ? item.id : undefined);
    invalidate();
  }
  function highlight(id: string, trigger: HTMLButtonElement) {
    setReturnTo(trigger);
    setActive(id);
    requestAnimationFrame(() => {
      const panel = paper.current;
      if (!panel) return;
      const mark = panel.querySelector("mark");
      if (!mark) return;
      mark.scrollIntoView({ block: "nearest" });
      if (window.matchMedia("(max-width: 900px)").matches) {
        panel.scrollIntoView({ block: "nearest" });
        panel
          .querySelector<HTMLButtonElement>(".back-finding")
          ?.focus({ preventScroll: true });
      }
    });
  }
  return (
    <>
      <Steps
        onStep={navigate}
        step={
          tab === "requirements"
            ? "Review"
            : tab === "questions"
              ? "Clarify"
              : "Finalize"
        }
      />
      <div className="review-grid" data-section={tab}>
        <aside>
          <div className="panel padded source-sheet" ref={paper}>
            <h2 className="with-icon">
              <MessageSquareText />
              Original request
            </h2>
            <p className="mt-1 text-sm">{categories[category]}</p>
            <div
              className="original"
              tabIndex={0}
              aria-label="Original message"
            >
              {evidence ? (
                <>
                  {evidence[0]}
                  <mark
                    className={
                      selected?.status === "confirmed" ? "green" : "gold"
                    }
                  >
                    {evidence[1]}
                  </mark>
                  {evidence[2]}
                </>
              ) : (
                source
              )}
            </div>
            <p className="hint" role="status">
              <ScanText size={16} />
              {evidence
                ? `Source characters ${selected!.start_offset}–${selected!.end_offset} (end excluded)`
                : selected?.provenance === "gap"
                  ? "Missing information has no source quote."
                  : selected?.provenance === "human"
                    ? "Your decision has no original source quote."
                    : "Select a source quote to highlight it."}
            </p>
            {returnTo && tab === "requirements" && (
              <button
                className="back-finding"
                onClick={() => {
                  returnTo?.focus();
                  returnTo?.scrollIntoView({ block: "center" });
                }}
              >
                Back to finding
              </button>
            )}
          </div>
          <div className="panel padded task-sheet mt-5">
            <div className="row-between">
              <h2 className="with-icon">
                <ClipboardList />
                Deliverables
              </h2>
              <span className="count">
                {checklist.filter((r) => completed.includes(r.id)).length} /{" "}
                {checklist.length}
              </span>
            </div>
            {checklist.length ? (
              <div className="mt-4">
                {checklist.map((r) => (
                  <label key={r.id} className="task">
                    <Checkbox
                      checked={completed.includes(r.id)}
                      onCheckedChange={(checked) => {
                        setApproved(false);
                        setPrinted(false);
                        setCompleted((old) =>
                          checked
                            ? [...old, r.id]
                            : old.filter((id) => id !== r.id),
                        );
                      }}
                    />
                    <span>{briefStatement(r)}</span>
                  </label>
                ))}
              </div>
            ) : (
              <p className="mt-3 text-sm">
                Add a required deliverable to start your checklist.
              </p>
            )}
          </div>
          {archived.length > 0 && (
            <details className="panel padded archive mt-5">
              <summary>Original evidence ({archived.length})</summary>
              {archived.map((r) => (
                <button
                  key={r.id}
                  className="block text-left underline text-sm my-2"
                  onClick={(e) => highlight("archive:" + r.id, e.currentTarget)}
                >
                  {r.source_quote}
                </button>
              ))}
            </details>
          )}
        </aside>
        <Tabs value={tab} onValueChange={navigate} className="panel results">
          <TabsList variant="line" aria-label="Review sections">
            {(
              [
                ["requirements", "Requirements", ScanText],
                ["questions", "Questions", CircleHelp],
                ["brief", "Brief", FileText],
              ] as const
            ).map(([value, label, Icon]) => (
              <TabsTrigger key={value} value={value}>
                <Icon />
                {label}
              </TabsTrigger>
            ))}
          </TabsList>
          <TabsContent
            value="requirements"
            forceMount
            className="data-[state=inactive]:hidden"
          >
            <div className="row-between mb-5">
              <h2>Requirements</h2>
              <Button size="sm" variant="outline" onClick={() => setEditor({})}>
                <Plus />
                Add
              </Button>
            </div>
            <div className="summary-line">
              {(["confirmed", "unclear", "missing"] as const).map(
                (status, i) => (
                  <button
                    key={status}
                    aria-pressed={filter === status}
                    onClick={() =>
                      setFilter(filter === status ? "all" : status)
                    }
                    className={"tone-" + i}
                  >
                    {rows.filter((r) => r.status === status).length} {status}
                  </button>
                ),
              )}
            </div>
            <p className="review-help">
              {filter !== "all" ? (
                <button className="underline" onClick={() => setFilter("all")}>
                  Show all findings
                </button>
              ) : (
                "Select a quote to see its source. Use the counts to filter."
              )}
            </p>
            {analysis.conflicts.length > 0 && !conflicts.length && (
              <p role="status" className="note">
                No active conflicts. Review remaining open decisions before
                sharing.
              </p>
            )}
            {conflicts.map((c) => (
              <section key={c.explanation} className="conflict">
                <h3 className="with-icon">
                  <AlertTriangle />
                  Scope conflict
                </h3>
                <p>{c.explanation}</p>
                {c.requirement_ids.map((id) => (
                  <button
                    key={id}
                    className="conflict-link"
                    onClick={(e) => highlight(id, e.currentTarget)}
                  >
                    {rows.find((r) => r.id === id)?.source_quote}
                  </button>
                ))}
                <div className="mt-2">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() =>
                      setEditor({
                        item: rows.find((r) => r.id === c.requirement_ids[0]),
                      })
                    }
                  >
                    Resolve conflict
                  </Button>
                </div>
              </section>
            ))}
            <RequirementList
              filter={filter}
              rows={rows}
              active={active}
              conflicts={conflicts}
              highlight={highlight}
              edit={(item) => setEditor({ item })}
              reject={(item) => change(item, false)}
            />
            <Button
              variant="outline"
              className="mt-5"
              onClick={() => navigate("questions")}
            >
              Review questions <ArrowRightIcon />
            </Button>
          </TabsContent>
          <TabsContent
            value="questions"
            forceMount
            className="data-[state=inactive]:hidden"
          >
            <div className="row-between">
              <h2>Client questions</h2>
              <CopyAction label="questions" value={questionText} />
            </div>
            <p className="mt-2 text-sm">
              {current.length} open · {questions.length - current.length}{" "}
              closed. Edit a question or enter a reply.
            </p>
            {!current.length && (
              <p className="note">No open questions. Write your own below.</p>
            )}
            {current.map((q, i) => {
              const key = q.requirement_ids.join(":");
              const linked = rows.filter(
                (r) => q.requirement_ids.includes(r.id) && open(r.id),
              );
              const conflict = conflicts.find((c) =>
                c.requirement_ids.some((id) => q.requirement_ids.includes(id)),
              );
              return (
                <div className="question" key={key}>
                  <label className="field">
                    <span>
                      {i + 1}. <span className="capitalize">{q.priority}</span>{" "}
                      priority
                    </span>
                    <textarea
                      rows={2}
                      value={q.question}
                      onChange={(e) => {
                        invalidate();
                        setQuestions((old) =>
                          old.map((item) =>
                            item === q
                              ? { ...q, question: e.target.value }
                              : item,
                          ),
                        );
                      }}
                    />
                  </label>
                  <div className="question-context">
                    <strong>
                      {conflict
                        ? "Conflicting terms"
                        : linked.some((r) => r.status === "missing")
                          ? "Missing decision"
                          : "Unclear scope"}
                    </strong>
                    {linked.map((r) => (
                      <span key={r.id}>{r.statement}</span>
                    ))}
                    {!conflict && (
                      <p className="w-full">
                        {impacts[linked[0]?.category] ??
                          "Clarify this before committing to the scope."}
                      </p>
                    )}
                  </div>
                  <Clarification
                    index={i + 1}
                    category={category}
                    review={(answer) =>
                      setEditor({
                        item: rows.find(
                          (r) => q.requirement_ids.includes(r.id) && open(r.id),
                        ),
                        question: q,
                        answer,
                      })
                    }
                  />
                </div>
              );
            })}
            {answers.map((a) => (
              <details className="question" key={a.ids.join(":")}>
                <summary>Reviewed answer · {a.question}</summary>
                <p className="whitespace-pre-wrap">{a.answer}</p>
              </details>
            ))}
            <label className="field mt-5">
              Additional questions
              <textarea
                rows={3}
                value={manual}
                placeholder="What else do you need to know?"
                onChange={(e) => {
                  setManual(e.target.value);
                  invalidate();
                }}
              />
            </label>
            <Button onClick={() => navigate("brief")}>
              Edit project brief <ArrowRightIcon />
            </Button>
          </TabsContent>
          <TabsContent
            value="brief"
            onCopy={(event) => {
              if (!ready) event.preventDefault();
            }}
          >
            <div className="row-between">
              <h2>Project brief</h2>
              <CopyAction
                key={String(ready)}
                label="brief"
                value={ready ? shareText : ""}
              />
            </div>
            <p className="text-sm mt-2 mb-5">
              {draft === null
                ? "Generated from your review"
                : "Manually edited"}{" "}
              · {rows.filter((r) => r.status !== "confirmed").length} open
              decisions
            </p>
            {stale && (
              <div className="note mb-4">
                <p role="alert">
                  Requirements changed. Your edits are preserved. Compare the
                  latest draft before sharing.
                </p>
                <details
                  className="my-3"
                  open={compared}
                  onToggle={(e) => setCompared(e.currentTarget.open)}
                >
                  <summary>Compare updated draft</summary>
                  <p className="whitespace-pre-wrap">{generated}</p>
                </details>
              </div>
            )}
            <div role="status" className="revision" data-approved={ready}>
              <strong>
                {ready ? "Approved for sharing" : "Review before sharing"}
              </strong>
              <p>
                {ready
                  ? "Copy and print include the checklist. Edits reset approval."
                  : "Check edits and deliverables yourself. Approve to unlock copy and print."}
              </p>
              {stale && !compared && (
                <p>
                  Open the comparison to review the latest changes before
                  approval.
                </p>
              )}
              {oldTerms.length > 0 && (
                <p role="alert">
                  Remove outdated wording or rebuild the draft ·{" "}
                  {oldTerms.join(" · ")}
                </p>
              )}
              {!ready && (
                <Button
                  size="sm"
                  disabled={
                    !brief.trim() || !!oldTerms.length || (stale && !compared)
                  }
                  onClick={() => {
                    setApproved(true);
                    setStale(false);
                  }}
                >
                  Approve brief
                </Button>
              )}
            </div>
            {taskText && !preview && (
              <details className="mb-4 text-sm">
                <summary>
                  Checklist included in export ({checklist.length})
                </summary>
                <p className="whitespace-pre-wrap">{taskText}</p>
              </details>
            )}
            <div className="doc-bar">
              <span>{preview ? "Export preview" : "Edit draft"}</span>
              <button
                aria-pressed={preview}
                onClick={() => setPreview(!preview)}
              >
                {preview ? "Return to editor" : "Preview document"}
              </button>
            </div>
            {preview ? (
              <DocumentText text={shareText} />
            ) : (
              <textarea
                className="draft"
                aria-label="Project brief"
                value={brief}
                rows={15}
                onChange={(e) => {
                  setPrinted(false);
                  setApproved(false);
                  setDraft(e.target.value);
                }}
              />
            )}
            <div className="row-between mt-4">
              <Button
                variant="outline"
                disabled={!ready}
                onClick={() => {
                  window.print();
                  setPrinted(true);
                }}
              >
                <Printer />
                Print / Save as PDF
              </Button>
              <Button
                variant="outline"
                disabled={draft === null}
                onClick={() => {
                  if (
                    window.confirm(
                      "Replace your edits with the current requirements?",
                    )
                  ) {
                    setApproved(false);
                    setPrinted(false);
                    setDraft(null);
                    setStale(false);
                  }
                }}
              >
                Rebuild draft
              </Button>
            </div>
            {printed && (
              <p role="status" className="text-sm mt-3">
                Print dialog requested. Select Save as PDF to keep a copy.
              </p>
            )}
          </TabsContent>
        </Tabs>
        {editor && (
          <DecisionEditor
            item={editor.item}
            initialText={editor.answer}
            listed={
              editor.item?.status === "confirmed"
                ? ids.includes(editor.item.id)
                : undefined
            }
            linked={
              linked.length > 1
                ? rows.filter((r) => linked.includes(r.id)).map((r) => r)
                : undefined
            }
            onClose={() => setEditor(null)}
            onSave={(r, d) => change(r, true, d)}
          />
        )}
      </div>
      <article className="brief-print">
        <PrintBrand />
        {ready ? (
          <DocumentText text={shareText} />
        ) : (
          <p>
            Printing locked. Review and approve this revision in BriefReady.
          </p>
        )}
      </article>
    </>
  );
}
