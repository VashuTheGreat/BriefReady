import { useState, useRef, useEffect } from "react";
import { Check, Copy } from "lucide-react";
import { Button } from "./ui/button";
import { decision } from "@/lib/review";
import type { Requirement } from "@/lib/contract";

export function CopyAction({ label, value }: { label: string; value: string }) {
  const [status, setStatus] = useState("");
  useEffect(() => {
    if (status === "Copied") {
      const timer = setTimeout(() => setStatus(""), 2200);
      return () => clearTimeout(timer);
    }
  }, [status]);
  async function copy() {
    try {
      await navigator.clipboard.writeText(value);
      setStatus("Copied");
    } catch {
      setStatus("Copy unavailable. Select the text and copy manually.");
    }
  }
  return (
    <div className="flex flex-col items-start gap-1">
      <Button
        variant="outline"
        size="sm"
        onClick={copy}
        disabled={!value.trim()}
      >
        {status === "Copied" ? <Check /> : <Copy />}Copy {label}
      </Button>
      <span
        className="text-xs text-muted-foreground empty:hidden"
        role="status"
      >
        {status}
      </span>
    </div>
  );
}

export function DecisionEditor({
  item,
  onSave,
  initialText,
  listed,
  linked,
  onClose,
}: {
  item?: Requirement;
  initialText?: string;
  listed?: boolean;
  linked?: Requirement[];
  onSave: (item: Requirement, deliverable: boolean) => void;
  onClose: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [text, setText] = useState(
    initialText ?? (item?.status === "confirmed" ? item.statement : ""),
  );
  const [scope, setScope] = useState<Requirement["scope_qualifier"]>(
    initialText
      ? "unknown"
      : item && item.scope_qualifier !== "unknown"
        ? item.scope_qualifier
        : "required",
  );
  const [deliverable, setDeliverable] = useState(
    listed ?? (!item || item.category === "functional"),
  );
  useEffect(() => {
    const d = dialog.current!;
    d.showModal();
    return () => d.close();
  }, []);
  return (
    <dialog
      ref={dialog}
      aria-labelledby="decision-title"
      onCancel={onClose}
      className="panel padded m-auto w-[min(440px,92%)]"
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (text.trim() && scope !== "unknown")
            onSave(
              decision(item?.id ?? crypto.randomUUID(), text, scope, item),
              scope === "required" && deliverable,
            );
        }}
      >
        <h2 id="decision-title">
          {initialText
            ? "Approve client answer"
            : linked
              ? "Resolve conflict"
              : item
                ? "Review requirement"
                : "Add requirement"}
        </h2>
        {item && !linked && <p className="mt-2 text-sm">{item.statement}</p>}
        {linked && (
          <div className="note">
            Confirm one decision to replace these items. The original evidence
            stays available.
            {linked.map((r) => (
              <button
                key={r.id}
                type="button"
                className="alternative"
                aria-pressed={text === r.statement}
                onClick={() => {
                  setText(r.statement);
                  setScope(r.scope_qualifier);
                  setDeliverable(
                    r.category === "functional" || r.category === "integration",
                  );
                }}
              >
                {r.statement} · {r.scope_qualifier}
              </button>
            ))}
            <small>
              Choose a source statement or write a custom agreement. Cancel to
              leave open.
            </small>
          </div>
        )}
        <label className="field mt-5">
          Your decision
          <textarea
            rows={3}
            value={text}
            onChange={(e) => setText(e.target.value)}
            required
            placeholder="Enter the agreed scope…"
          />
        </label>
        <label className="field">
          Scope
          <select
            value={scope}
            onChange={(e) => setScope(e.target.value as typeof scope)}
          >
            {(initialText || scope === "unknown") && (
              <option value="unknown" disabled>
                Choose the agreed scope
              </option>
            )}
            {["required", "excluded", "optional", "conditional"].map(
              (value) => (
                <option key={value} value={value}>
                  {value}
                </option>
              ),
            )}
          </select>
        </label>
        {scope === "required" && (
          <label className="flex gap-2 text-sm items-center">
            <input
              type="checkbox"
              checked={deliverable}
              onChange={(e) => setDeliverable(e.target.checked)}
            />
            Add to deliverables
          </label>
        )}
        <p className="my-5 text-sm">
          This will be marked as a human decision. The original message stays
          unchanged.
        </p>
        <div className="flex flex-wrap justify-end gap-2">
          <Button type="button" onClick={onClose} variant="outline">
            Cancel
          </Button>
          <Button disabled={!text.trim() || scope === "unknown"}>
            Confirm decision
          </Button>
        </div>
      </form>
    </dialog>
  );
}
