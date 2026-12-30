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
  ScanText,
} from "lucide-react";
import {
  categories,
  eligible,
  span,
  type Analysis,
  type Category,
  type Requirement,
} from "@/lib/contract";
import { compose, type AnswerDraft } from "@/lib/review";
import { Button } from "./ui/button";
import { Checkbox } from "./ui/checkbox";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "./ui/tabs";
import { CopyAction, DecisionEditor } from "./actions";

type ReviewProps = { source: string; category: Category; example?: Analysis };
export function Review({ source, category, example }: ReviewProps) {
  const [rows, setRows] = useState(example?.requirements ?? []);
  const [ids, setIds] = useState(example?.deliverables_checklist ?? []);
  const [completed, setCompleted] = useState<string[]>([]);
  const [active, setActive] = useState<string | undefined>(rows[0]?.id);
  const [editor, setEditor] = useState<{ item?: Requirement } | null>(null);
  const [draft, setDraft] = useState<string | null>(null);
  const [stale, setStale] = useState(false);
  const [questions, setQuestions] = useState(
    example?.clarification_questions ?? [],
  );
  const [answers, setAnswers] = useState<Record<string, AnswerDraft>>({});
  const [manual, setManual] = useState("");

  const [tab, setTab] = useState("requirements");
  const paper = useRef<HTMLDivElement>(null);
  const selected = rows.find((r) => r.id === active);
  const evidence = selected && span(source, selected);
  const open = (id: string) =>
    rows.some((r) => r.id === id && r.status !== "confirmed");
  const conflicts =
    example?.conflicts.filter((c) => c.requirement_ids.every(open)) ?? [];
  const checklist = rows.filter((r) => eligible(r) && ids.includes(r.id));
  const current = questions.filter((q) => q.requirement_ids.some(open));
  const questionText = [...current.map((q) => q.question), manual]
    .filter((s) => s.trim())
    .join("\n\n");
  const generated = compose(rows);
  const brief = draft ?? generated;
  function change(item: Requirement, keep: boolean, deliverable = false) {
    const linked = keep
      ? (conflicts.find((c) => c.requirement_ids.includes(item.id))
          ?.requirement_ids ?? [])
      : [];
    setRows((old) => [
      ...old.filter((r) => r.id !== item.id && !linked.includes(r.id)),
      ...(keep ? [item] : []),
    ]);
    setIds((old) => [
      ...old.filter((id) => id !== item.id),
      ...(deliverable ? [item.id] : []),
    ]);
    setCompleted((old) => old.filter((id) => id !== item.id));
    setEditor(null);
    setActive(keep ? item.id : undefined);
    if (draft !== null) setStale(true);
  }
  function highlight(id: string) {
    setActive(id);
    requestAnimationFrame(() => {
      const panel = paper.current;
      if (!panel) return;
      const target = panel.querySelector("mark") ?? panel;
      target.scrollIntoView({ block: "nearest" });
    });
  }
  return (
    <div className="review-grid">
      <aside>
        <div className="panel padded" ref={paper}>
          <h2 className="with-icon">
            <MessageSquareText />
            Original request
          </h2>
          <p className="mt-1 text-sm">{categories[category]}</p>
          <div className="original" tabIndex={0} aria-label="Original message">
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
        </div>
        <div className="panel padded mt-5">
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
                    onCheckedChange={(checked) =>
                      setCompleted((old) =>
                        checked
                          ? [...old, r.id]
                          : old.filter((id) => id !== r.id),
                      )
                    }
                  />
                  <span>{r.statement}</span>
                </label>
              ))}
            </div>
          ) : (
            <p className="mt-3 text-sm">
              Add a required deliverable to start your checklist.
            </p>
          )}
        </div>
      </aside>
      <Tabs value={tab} onValueChange={setTab} className="panel results">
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
        <TabsContent value="requirements">
          <div className="row-between mb-5">
            <h2>Requirements</h2>
            <Button size="sm" variant="outline" onClick={() => setEditor({})}>
              <Plus />
              Add
            </Button>
          </div>
          {!example && (
            <p className="note mb-4">
              Automated analysis is offline. Add confirmed decisions manually,
              or edit your request to try a synthetic example.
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
                  className="underline mr-4"
                  onClick={() => highlight(id)}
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
            onClick={() => setTab("questions")}
          >
            Review questions <ArrowRightIcon />
          </Button>
        </TabsContent>
        <TabsContent value="questions">
          <div className="row-between">
            <h2>Client questions</h2>
            <CopyAction label="questions" value={questionText} />
          </div>
          <p className="mt-2 text-sm">
            Edit before copying. Answer notes stay separate from the original
            request and brief.
          </p>
          {!current.length && (
            <p className="note">
              No open example questions. Write your own below.
            </p>
          )}
          {current.map((q, i) => {
            const key = q.requirement_ids.join(":");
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
                    onChange={(e) =>
                      setQuestions((old) =>
                        old.map((item) =>
                          item === q
                            ? { ...q, question: e.target.value }
                            : item,
                        ),
                      )
                    }
                  />
                </label>
                <details>
                  <summary>Client answer notes</summary>
                  <textarea
                    rows={2}
                    aria-label={"Answer " + (i + 1)}
                    placeholder="Keep a local note for manual review…"
                    value={answers[key]?.answer ?? ""}
                    onChange={(e) =>
                      setAnswers({
                        ...answers,
                        [key]: { question: q, answer: e.target.value },
                      })
                    }
                  />
                </details>
              </div>
            );
          })}
          <label className="field mt-5">
            Additional questions
            <textarea
              rows={3}
              value={manual}
              placeholder="What else do you need to know?"
              onChange={(e) => setManual(e.target.value)}
            />
          </label>
          <Button onClick={() => setTab("brief")}>
            Edit project brief <ArrowRightIcon />
          </Button>
        </TabsContent>
        <TabsContent value="brief">
          <div className="row-between">
            <h2>Project brief</h2>
            <CopyAction label="brief" value={brief} />
          </div>
          <p className="text-sm mt-2 mb-5">
            Edit the draft directly. Review any changes before sharing.
          </p>
          {stale && (
            <p className="note mb-4" role="alert">
              Requirements changed. Your edits are preserved. Update the text or
              rebuild the draft.
            </p>
          )}
          <textarea
            className="draft"
            aria-label="Project brief"
            value={brief}
            rows={17}
            onChange={(e) => setDraft(e.target.value)}
          />
          <Button
            variant="outline"
            className="mt-4"
            disabled={draft === null}
            onClick={() => {
              if (
                window.confirm(
                  "Replace your edits with the current requirements?",
                )
              ) {
                setDraft(null);
                setStale(false);
              }
            }}
          >
            Rebuild draft
          </Button>
        </TabsContent>
      </Tabs>
      {editor && (
        <DecisionEditor
          item={editor.item}
          onClose={() => setEditor(null)}
          onSave={(r, d) => change(r, true, d)}
        />
      )}
    </div>
  );
}
