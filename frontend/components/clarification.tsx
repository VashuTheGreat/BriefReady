import { useEffect, useRef, useState } from "react";
import type { Analysis, Category } from "@/lib/contract";
import { lengthOf, limit } from "@/lib/contract";
import { Button } from "./ui/button";
import { modes, useAnalysis } from "./use-analysis";

export function Clarification({
  index,
  category,
  review,
}: {
  index: number;
  category: Category;
  review: (answer: string) => void;
}) {
  const [answer, setAnswer] = useState("");
  const [consent, setConsent] = useState(false);
  const [result, setResult] = useState<Analysis | null>(null);
  const { run, busy, cancel, error, setError } = useAnalysis();
  const reviewButton = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const button = reviewButton.current;
    if (!result || !button?.closest("details[open]")) return;
    button.scrollIntoView({ block: "nearest" });
  }, [result]);
  const tooLong = lengthOf(answer) > limit;
  function submit() {
    setConsent(false);
    setResult(null);
    void run(
      {
        client_message: answer,
        project_category: category,
        ai_consent: consent,
      },
      setResult,
    );
  }
  return (
    <details>
      <summary>Enter client answer</summary>
      <p className="text-sm">Leave out private details.</p>
      <textarea
        aria-label={"Answer " + index}
        rows={2}
        disabled={busy}
        value={answer}
        onChange={(e) => {
          setAnswer(e.target.value);
          setResult(null);
          setError("");
          setConsent(false);
        }}
      />
      {tooLong && <p role="alert">Shorten your answer to 20,000 characters.</p>}
      <label className="flex items-center gap-2 my-3 text-sm">
        <input
          type="checkbox"
          disabled={busy}
          checked={consent}
          onChange={(e) => setConsent(e.target.checked)}
        />
        Allow Groq AI review for this answer only. Groq’s retention policies
        apply.
      </label>
      {error && <p role="alert">{error}</p>}
      {busy ? (
        <Button variant="outline" onClick={cancel}>
          Cancel answer analysis
        </Button>
      ) : (
        !result && (
          <Button
            size="sm"
            variant="outline"
            disabled={!answer.trim() || tooLong}
            onClick={submit}
          >
            {error ? "Retry answer" : "Analyze answer"}
          </Button>
        )
      )}
      {result && (
        <div className="note" role="status">
          <strong>Answer review · {modes[result.processing_mode]}</strong>
          {result.warnings.map((w) => (
            <p key={w}>{w}</p>
          ))}
          {result.requirements
            .filter((r) => r.provenance === "source")
            .map((r) => (
              <p key={r.id}>
                {r.status} · {r.scope_qualifier} — {r.statement}
              </p>
            ))}
          {!result.requirements.some((r) => r.provenance === "source") && (
            <p>No source findings. Check the answer manually.</p>
          )}
          {result.conflicts.map((c) => (
            <p key={c.explanation}>{c.explanation}</p>
          ))}
          <p className="mb-3">
            Only approved wording replaces the linked findings.
          </p>
          <Button ref={reviewButton} size="sm" onClick={() => review(answer)}>
            Review decision
          </Button>
        </div>
      )}
    </details>
  );
}
