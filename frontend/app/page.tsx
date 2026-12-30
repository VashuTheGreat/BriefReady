import Link from "next/link";
import {
  ArrowRight,
  ArrowUpRight,
  CircleCheck,
  CircleDashed,
  CircleHelp,
  FileCheck2,
  ListChecks,
  LockKeyhole,
  MessageSquareText,
  ScanText,
  ShieldCheck,
  Play,
} from "lucide-react";
import { Button } from "@/components/ui/button";

function Preview() {
  return (
    <figure
      className="preview"
      aria-label="Synthetic example of a client request and project brief"
    >
      <div className="paper source-paper">
        <div className="paper-label">
          <MessageSquareText /> Client request
        </div>
        <p>
          “We need a <mark className="green">website for our café</mark> with an{" "}
          <mark className="green">online menu</mark>. We’d love a{" "}
          <mark className="gold">modern look</mark> and need it{" "}
          <mark className="gold">ASAP</mark>.”
        </p>
      </div>
      <svg className="curve" viewBox="0 0 100 120" aria-hidden="true">
        <path d="M12 5C-4 65 33 72 46 52S31 21 25 52Q19 96 88 102M76 89L91 102L74 114" />
      </svg>
      <div className="paper brief-paper">
        <div className="flex justify-between items-center pb-4">
          <div className="paper-label">
            <FileCheck2 /> Project brief
          </div>
          <span className="sample">Example</span>
        </div>
        <div className="preview-row">
          <CircleCheck />
          Website with online menu <span>Confirmed</span>
        </div>
        <div className="preview-row">
          <CircleHelp />
          Style and timeline <span>Unclear</span>
        </div>
        <div className="preview-row">
          <CircleDashed />
          Project budget <span>Missing</span>
        </div>
        <svg className="rays" viewBox="0 0 55 55" aria-hidden="true">
          <path d="M6 26L11 4M18 32L39 12M26 45L50 40" />
        </svg>
      </div>
    </figure>
  );
}
const steps = [
  [
    MessageSquareText,
    "Paste a request",
    "Start with a client email, chat message or rough project notes.",
  ],
  [
    ScanText,
    "Check the evidence",
    "Select a requirement to see its exact source. Flag gaps and conflicting details.",
  ],
  [
    ListChecks,
    "Finalize your brief",
    "Edit the scope, check deliverables and copy your brief and questions separately.",
  ],
] as const;
export default function Home() {
  return (
    <main id="main">
      <section className="wrap hero">
        <div>
          <h1>
            Clarity before
            <br />
            <em>commitment.</em>
          </h1>
          <p className="lede">
            Turn vague client requests into editable project briefs. See what’s
            confirmed, what’s unclear, and what to ask next.
          </p>
          <div className="flex flex-wrap gap-3">
            <Button size="lg" asChild>
              <Link href="/workspace">
                Open workspace <ArrowRight />
              </Link>
            </Button>
            <Button variant="outline" size="lg" asChild>
              <Link href="/workspace?example=cafe">
                <Play className="size-4" />
                Try an example
              </Link>
            </Button>
          </div>
          <div className="mt-5 flex items-center gap-2 text-sm text-muted-foreground">
            <LockKeyhole size={15} />
            No sign-up <span aria-hidden>·</span> AI is optional
          </div>
        </div>
        <Preview />
      </section>
      <section className="steps">
        <div className="wrap">
          <h2>How it works</h2>
          <div className="step-grid">
            {steps.map(([Icon, title, text], i) => (
              <article key={title}>
                <div className="step-head">
                  <div>
                    <Icon size={24} />
                  </div>
                  <span>0{i + 1}</span>
                </div>
                <h3>{title}</h3>
                <p>{text}</p>
              </article>
            ))}
          </div>
        </div>
      </section>
      <section className="wrap privacy">
        <ShieldCheck size={29} />
        <div>
          <h2>Private by default</h2>
          <p>
            BriefReady analyzes messages on our server without saving them. Only
            opt in if you agree to send the submitted text to Groq for AI
            review. Groq’s own data retention policies apply. Leave out
            confidential details. Verify the scope before sharing.
          </p>
        </div>
        <Link href="/evaluation">
          Evaluation method <ArrowUpRight size={16} />
        </Link>
      </section>
    </main>
  );
}
