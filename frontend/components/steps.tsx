import { ChevronRight } from "lucide-react";
export function Steps({ step }: { step: string }) {
  return (
    <ol aria-label="Workflow" className="workflow-steps">
      {["Request", "Review", "Clarify", "Finalize"].map((name, i) => (
        <li key={name} aria-current={step === name ? "step" : undefined}>
          {i > 0 && <ChevronRight size={13} aria-hidden />}
          {name}
        </li>
      ))}
    </ol>
  );
}
