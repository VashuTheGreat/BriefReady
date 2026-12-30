import { useState } from "react";
import type { Analysis, Category, Question } from "@/lib/contract";
import { lengthOf, limit } from "@/lib/contract";
import { Button } from "./ui/button";
import { modes, useAnalysis } from "./use-analysis";

export function Clarification({
  question,
  index,
  category,
  review,
}: {
  question: Question;
  index: number;
  category: Category;
  review: (answer: string) => void;
}) {
  const [answer, setAnswer] = useState("");
  const [consent, setConsent] = useState(false);
  const [result, setResult] = useState<Analysis | null>(null);
  const { run, busy, cancel, error, setError } = useAnalysis();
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
      <p className="text-sm">
        Analyze this answer separately. Leave out private details. Nothing
        changes until you confirm a decision.
      </p>
      <textarea
        aria-label={"Answer " + index}
        rows={3}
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
        <Button
          size="sm"
          variant="outline"
          disabled={!answer.trim() || tooLong}
          onClick={submit}
        >
          {error ? "Retry answer" : "Analyze answer"}
        </Button>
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
            Check the wording and scope for “{question.question}” before
            approving.
          </p>
          <Button size="sm" onClick={() => review(answer)}>
            Review decision
          </Button>
        </div>
      )}
    </details>
  );
}
