"use client";
import { useState } from "react";
import {
  CircleCheck,
  CircleHelp,
  CircleDashed,
  FileText,
  ScanText,
} from "lucide-react";
const findings = [
  {
    icon: CircleCheck,
    status: "Confirmed",
    text: "Website with an online menu",
    detail: "The client explicitly asked for both.",
  },
  {
    icon: CircleHelp,
    status: "Unclear",
    text: "Visual style and timing",
    detail: "Ask for a design reference and a specific launch date.",
  },
  {
    icon: CircleDashed,
    status: "Missing",
    text: "Project budget",
    detail: "No amount appears in the request. Ask for a range.",
  },
];
export function Preview() {
  const [selected, setSelected] = useState(1);
  const [brief, setBrief] = useState(false);
  return (
    <figure className="demo" aria-label="Interactive synthetic example">
      <div className="manuscript">
        <figcaption className="row-between">
          <span>
            <FileText size={16} /> Café website
          </span>
          <small>Example</small>
        </figcaption>
        <blockquote>
          “We need a{" "}
          <mark className={selected === 0 ? "green" : ""}>
            website for our café with an online menu
          </mark>
          . We’d love a{" "}
          <mark className={selected === 1 ? "gold" : ""}>modern look</mark> and
          need it <mark className={selected === 1 ? "gold" : ""}>ASAP</mark>.”
        </blockquote>
        <div className="demo-switch">
          <button aria-pressed={!brief} onClick={() => setBrief(false)}>
            Evidence
          </button>
          <button aria-pressed={brief} onClick={() => setBrief(true)}>
            Draft brief
          </button>
        </div>
        {!brief ? (
          <div className="findings">
            {findings.map(({ icon: Icon, status, text }, i) => (
              <button
                key={status}
                aria-pressed={i === selected}
                onClick={() => setSelected(i)}
              >
                <span className={"tone-" + i}>
                  <Icon size={17} />
                  {status}
                </span>
                {text}
              </button>
            ))}
          </div>
        ) : (
          <div className="extract">
            <strong>Confirmed scope</strong>
            <p>Build a café website with an online menu.</p>
            <strong>To be confirmed</strong>
            <p>Design references, delivery date and budget.</p>
          </div>
        )}
        <div className="trace" role="status">
          <ScanText size={17} />
          {brief
            ? "Only confirmed requirements enter the checklist."
            : findings[selected].detail}
        </div>
      </div>
    </figure>
  );
}
