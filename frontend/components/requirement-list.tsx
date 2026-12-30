import { useState } from "react";
import {
  Check,
  CircleCheck,
  CircleDashed,
  CircleHelp,
  Pencil,
  Quote,
  X,
} from "lucide-react";
import { Button } from "./ui/button";
import type { Analysis, Requirement } from "@/lib/contract";
const groups = [
  ["confirmed", "Confirmed", CircleCheck],
  ["unclear", "Unclear", CircleHelp],
  ["missing", "Missing", CircleDashed],
] as const;

interface RequirementListProps {
  filter: string;
  rows: Requirement[];
  active?: string;
  conflicts: Analysis["conflicts"];
  highlight: (id: string, trigger: HTMLButtonElement) => void;
  edit: (row: Requirement) => void;
  reject: (row: Requirement) => void;
}
export function RequirementList({
  filter,
  rows,
  active,
  conflicts,
  highlight,
  edit,
  reject,
}: RequirementListProps) {
  const [approved, setApproved] = useState<string[]>([]);
  return (
    <>
      {" "}
      {groups.map(([status, label, Icon]) => {
        if (filter !== "all" && filter !== status) return null;
        const items = rows.filter((r) => r.status === status);
        return (
          <section className={"group-list " + status} key={status}>
            <h3>
              <Icon size={18} />
              {label}
              <span>{items.length}</span>
            </h3>
            {!items.length && (
              <p className="text-sm py-3">No {label.toLowerCase()} items.</p>
            )}
            {items.map((r) => {
              const locked = conflicts.some((c) =>
                c.requirement_ids.includes(r.id),
              );
              return (
                <div
                  className={
                    "requirement " + (r.id === active ? "selected" : "")
                  }
                  key={r.id}
                >
                  <button
                    className="text-left min-w-0"
                    aria-pressed={r.id === active}
                    onClick={(e) => highlight(r.id, e.currentTarget)}
                  >
                    <strong>{r.statement}</strong>
                    {r.source_quote ? (
                      <small>
                        <Quote size={13} />{" "}
                        {locked
                          ? "Conflicting"
                          : r.scope_qualifier === "unknown"
                            ? "Needs detail"
                            : r.scope_qualifier}{" "}
                        · {r.category.replace("_", " ")}{" "}
                        {r.source_quote !== r.statement
                          ? " · " + r.source_quote
                          : ""}
                      </small>
                    ) : (
                      <small>
                        {r.provenance === "human"
                          ? "Human decision · " + r.scope_qualifier
                          : r.clarification_question}
                      </small>
                    )}
                    {r.provenance === "source" && approved.includes(r.id) && (
                      <small>Reviewed</small>
                    )}
                  </button>
                  <div className="tools">
                    {status === "confirmed" && r.provenance === "source" && (
                      <Button
                        variant="ghost"
                        size="icon-sm"
                        aria-pressed={approved.includes(r.id)}
                        aria-label={"Confirm " + r.statement}
                        title="Mark reviewed"
                        onClick={() =>
                          setApproved((old) =>
                            old.includes(r.id)
                              ? old.filter((id) => id !== r.id)
                              : [...old, r.id],
                          )
                        }
                      >
                        <Check />
                      </Button>
                    )}
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      aria-label={"Edit " + r.statement}
                      title={locked ? "Resolve conflict" : "Edit and confirm"}
                      onClick={() => edit(r)}
                    >
                      <Pencil />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      aria-label={"Reject " + r.statement}
                      title="Reject"
                      onClick={() => reject(r)}
                    >
                      <X />
                    </Button>
                  </div>
                </div>
              );
            })}
          </section>
        );
      })}
    </>
  );
}
