"use client";
import { useState, useRef, useEffect } from "react";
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
import { Steps } from "./steps";
import { useAnalysis, modes } from "./use-analysis";
import { Review } from "./review";

const icons = [Globe, Smartphone, Megaphone];
export function Workspace() {
  const query = useSearchParams();
  const initial = examples.find((e) => e.key === query.get("example"));
  const [session, setSession] = useState<Analysis | null>(null);
  const [source, setSource] = useState(initial?.source ?? "");
  const [category, setCategory] = useState<Category>(
    initial?.category ?? "other",
  );
  const [consent, setConsent] = useState(false);
  const { busy, error, setError, cancel, run } = useAnalysis();
  const editor = useRef<HTMLTextAreaElement>(null);
  const count = lengthOf(source);
  const autoExample = query.get("run") === "1" ? initial : undefined;
  const analyzeExample = run;
  useEffect(() => {
    if (!autoExample) return;
    const task = window.setTimeout(() => {
      window.history.replaceState(null, "", "/workspace");
      void analyzeExample(
        {
          client_message: autoExample.source,
          project_category: autoExample.category,
          ai_consent: false,
        },
        openReview,
      );
    }, 0);
    return () => window.clearTimeout(task);
  }, [autoExample, analyzeExample]);
  function openReview(result: Analysis) {
    setSession(result);
    window.scrollTo(0, 0);
    requestAnimationFrame(() =>
      document.getElementById("review-heading")?.focus(),
    );
  }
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
  function sample(next: (typeof examples)[number]) {
    if (
      source &&
      source !== next.source &&
      !window.confirm("Replace the current message with this example?")
    )
      return;
    setSource(next.source);
    setCategory(next.category);
    setConsent(false);
    setError("");
    editor.current?.focus();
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
    setConsent(false);
    await run(
      {
        client_message: source,
        project_category: category,
        ai_consent: consent,
      },
      openReview,
    );
  }
  if (session)
    return (
      <>
        <div className="work-title">
          <div>
            <span className="eyebrow">
              {modes[session.processing_mode]} ·{" "}
              {Math.round(session.elapsed_ms)} ms
            </span>
            <h1 id="review-heading" tabIndex={-1}>
              {session.project_summary.title}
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
        {session.warnings.map((w) => (
          <p role="status" className="note mb-4" key={w}>
            {w}
          </p>
        ))}
        <Review analysis={session} />
      </>
    );
  return (
    <>
      <div className="work-title">
        <div>
          <div className="kicker">Workspace</div>
          <h1>Start a project brief</h1>
          <p>
            Paste the original message. Keep the wording and line breaks intact.
          </p>
        </div>
      </div>
      <Steps step="Request" />
      <div className="start-grid">
        <form
          className="panel padded request-sheet"
          aria-busy={busy}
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
                onChange={(e) => {
                  setCategory(e.target.value as Category);
                  setConsent(false);
                }}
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
              rows={7}
              value={source}
              aria-invalid={!!error || count > limit}
              aria-describedby="count warning"
              placeholder="Paste an email, chat message, or project notes here…"
              onChange={(e) => {
                setSource(e.target.value);
                setConsent(false);
                setError("");
              }}
            />
            <p className="hint mt-2" id="warning">
              <ShieldCheck size={16} />
              Use text you have permission to share. Remove names and secrets.
            </p>
            <label className="consent flex items-start gap-3 my-6 text-sm cursor-pointer">
              <Checkbox
                checked={consent}
                onCheckedChange={(v) => setConsent(v === true)}
                className="mt-0.5"
              />
              <span>
                Allow AI assistance for this request
                <span className="block text-muted-foreground mt-1 text-[13px]">
                  Server analysis is session-only. Opt in to send this request
                  to Groq under its retention policies.
                </span>
              </span>
            </label>
            <Button
              size="lg"
              className="w-full disabled:opacity-100"
              disabled={busy}
              type="submit"
            >
              {busy ? (
                <>
                  <LoaderCircle className="animate-spin" />
                  <span role="status">Analyzing request…</span>
                </>
              ) : (
                <>
                  {error && source.trim() && count <= limit
                    ? "Retry analysis"
                    : "Analyze request"}{" "}
                  <ArrowRight />
                </>
              )}
            </Button>
          </fieldset>
          {busy && (
            <Button
              className="mt-2 w-full"
              variant="outline"
              type="button"
              onClick={cancel}
            >
              Cancel analysis
            </Button>
          )}
          {busy && (
            <p className="mt-2 text-sm text-muted-foreground">
              The first request after inactivity can take about a minute.
            </p>
          )}
          {error && (
            <p role="alert" className="text-destructive text-sm input-error">
              {error}
            </p>
          )}
        </form>
        <aside>
          <div className="panel padded">
            <h2 className="with-icon">
              <ClipboardList />
              Try an example
            </h2>
            <p className="mt-2 text-sm mb-5">
              Load a synthetic request, then analyze it.
            </p>
            {examples.map((e, i) => {
              const Icon = icons[i];
              return (
                <button
                  key={e.key}
                  className="example"
                  disabled={busy}
                  onClick={() => sample(e)}
                >
                  <span className="icon-box">
                    <Icon size={20} />
                  </span>
                  <span>
                    {e.title}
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
            <strong>Keep your work</strong>
            <p>
              Your review lasts for this page only. Copy the final brief or save
              a PDF before leaving.
            </p>
          </div>
        </aside>
      </div>
    </>
  );
}
