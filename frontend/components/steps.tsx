import { Check } from "lucide-react";
const names = ["Request", "Review", "Clarify", "Finalize"];
export function Steps({
  step,
  onStep,
}: {
  step: string;
  onStep?: (tab: string) => void;
}) {
  const active = names.indexOf(step);
  return (
    <ol aria-label="Workflow" className="workflow-steps">
      {names.map((name, i) => {
        const content = (
          <>
            <span>{i < active ? <Check size={14} /> : i + 1}</span>
            {name}
          </>
        );
        return (
          <li
            key={name}
            data-complete={i < active}
            aria-current={step === name ? "step" : undefined}
          >
            {onStep && i > 0 ? (
              <button
                onClick={() =>
                  onStep(["", "requirements", "questions", "brief"][i])
                }
              >
                {content}
              </button>
            ) : (
              <div>{content}</div>
            )}
          </li>
        );
      })}
    </ol>
  );
}
