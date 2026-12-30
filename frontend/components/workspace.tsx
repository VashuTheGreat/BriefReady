"use client";
import { useState, useRef } from "react";
import { useSearchParams } from "next/navigation";
import {
  ArrowRight,
  ArrowLeft,
  ArrowUpRight,
  ClipboardList,
  FileText,
  Globe,
  LoaderCircle,
  Megaphone,
  Plus,
  ShieldCheck,
  Smartphone,
} from "lucide-react";
import { Button } from "./ui/button";
import { Checkbox } from "./ui/checkbox";
import { examples } from "@/lib/examples";
import {
  categories,
  limit,
  lengthOf,
  type Category,
  type Analysis,
} from "@/lib/contract";
import { Review } from "./review";

type Session = { source: string; category: Category; example?: Analysis };
const sampleSession = (example: Analysis): Session => ({
  source: example.original_text,
  category: example.project_summary.category,
  example,
});
const icons = [Globe, Smartphone, Megaphone];
export function Workspace() {
  const query = useSearchParams();
  const initial = examples.find(
    (e) => e.analysis_id === "synthetic-" + query.get("example"),
  );
  const [session, setSession] = useState<Session | null>(
    initial ? sampleSession(initial) : null,
  );
  const [source, setSource] = useState(initial?.original_text ?? "");
  const [category, setCategory] = useState<Category>(
    initial?.project_summary.category ?? "other",
  );
  const [consent, setConsent] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const editor = useRef<HTMLTextAreaElement>(null);
  const count = lengthOf(source);
  function reset(edit = false) {
    if (
      session &&
      !window.confirm("Leave this review? Your local edits will be cleared.")
    )
      return;
    setSource(edit ? source : "");
    setCategory(edit ? category : "other");
    setConsent(false);
    setError("");
    setSession(null);
    if (query.has("example"))
      window.history.replaceState(null, "", "/workspace");
    requestAnimationFrame(() => editor.current?.focus());
  }
  function open(next: Session) {
    if (
      next.example &&
      source &&
      source !== next.source &&
      !window.confirm("Replace the current message with this example?")
    )
      return;
    setSource(next.source);
    setCategory(next.category);
    setConsent(false);
    setError("");
    setSession(next);
    window.scrollTo(0, 0);
    requestAnimationFrame(() =>
      document.getElementById("review-heading")?.focus(),
    );
  }
  async function submit() {
    if (!source.trim() || count > limit) {
      setError(
        count > limit
          ? "Shorten your request to 20,000 characters."
          : "Paste a client request or choose an example.",
      );
      editor.current?.focus();
      return;
    }
    setBusy(true);
    // Yield to the browser before opening a local review, without sending the text.
    await new Promise((resolve) =>
      requestAnimationFrame(() => requestAnimationFrame(resolve)),
    );
    const example = examples.find(
      (e) =>
        e.original_text === source && category === e.project_summary.category,
    );
    open({ source, category, example });
    setBusy(false);
  }
  if (session)
    return (
      <>
        <div className="work-title">
          <div>
            <span className="eyebrow">
              {session.example ? "Synthetic example" : "Manual review"} · No
              live analysis
            </span>
            <h1 id="review-heading" tabIndex={-1}>
              {session.example?.project_summary.title ?? "Project review"}
            </h1>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button variant="outline" onClick={() => reset(true)}>
              <ArrowLeft />
              Edit request
            </Button>
            <Button onClick={() => reset()}>
              <Plus />
              New request
            </Button>
          </div>
        </div>
        <Review {...session} />
      </>
    );
  return (
    <>
      <div className="work-title">
        <div>
          <h1>Workspace</h1>
          <p>Start with a client message or explore a sample brief.</p>
        </div>
      </div>
      <div className="start-grid">
        <form
          className="panel padded"
          onSubmit={(e) => {
            e.preventDefault();
            void submit();
          }}
        >
          <div className="row-between mb-6">
            <h2 className="with-icon">
              <FileText />
              Client request
            </h2>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              disabled={busy}
              onClick={() => reset()}
            >
              Reset
            </Button>
          </div>
          <fieldset disabled={busy}>
            <label className="field">
              Project category
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value as Category)}
              >
                {Object.entries(categories).map(([value, label]) => (
                  <option value={value} key={value}>
                    {label}
                  </option>
                ))}
              </select>
            </label>
            <div className="row-between text-sm mb-2">
              <label className="font-medium" htmlFor="request">
                Client message
              </label>
              <span
                id="count"
                className={
                  count > limit ? "text-destructive" : "text-muted-foreground"
                }
              >
                {count.toLocaleString("en-US")} / 20,000
              </span>
            </div>
            <textarea
              ref={editor}
              id="request"
              rows={8}
              value={source}
              aria-invalid={!!error || count > limit}
              aria-describedby="count warning"
              placeholder="Paste an email, chat message, or project notes here…"
              onChange={(e) => {
                setSource(e.target.value);
                setError("");
              }}
            />
            {error && (
              <p role="alert" className="text-destructive text-sm">
                {error}
              </p>
            )}
            <p className="hint mt-2" id="warning">
              <ShieldCheck size={16} />
              Leave out passwords, private names and confidential details.
            </p>
            <label className="flex items-start gap-3 my-6 text-sm cursor-pointer">
              <Checkbox
                checked={consent}
                onCheckedChange={(v) => setConsent(v === true)}
                className="mt-0.5"
              />
              <span>
                Allow AI assistance for this request
                <span className="block text-muted-foreground mt-1 text-[13px]">
                  Preview only. AI is offline and your text stays in this tab.
                </span>
              </span>
            </label>
            <Button size="lg" className="w-full" disabled={busy} type="submit">
              {busy ? (
                <>
                  <LoaderCircle className="animate-spin" />
                  Opening review…
                </>
              ) : (
                <>
                  Review request <ArrowRight />
                </>
              )}
            </Button>
          </fieldset>
        </form>
        <aside>
          <div className="panel padded">
            <h2 className="with-icon">
              <ClipboardList />
              Try an example
            </h2>
            <p className="mt-2 text-sm mb-5">
              Explore a prepared analysis with synthetic data.
            </p>
            {examples.map((e, i) => {
              const Icon = icons[i];
              return (
                <button
                  key={e.analysis_id}
                  className="example"
                  disabled={busy}
                  onClick={() => open(sampleSession(e))}
                >
                  <span className="icon-box">
                    <Icon size={20} />
                  </span>
                  <span>
                    {e.project_summary.title}
                    <small>
                      {
                        [
                          "Scope and missing budget",
                          "Conflicting deadlines",
                          "Multiline source and emoji",
                        ][i]
                      }
                    </small>
                  </span>
                  <ArrowUpRight size={17} />
                </button>
              );
            })}
          </div>
          <div className="note">
            <strong>About this preview</strong>
            <p>
              Examples include prewritten results. With your own message, you
              can add decisions, manage deliverables and write your brief
              manually. Automated analysis is pending.
            </p>
          </div>
        </aside>
      </div>
    </>
  );
}
