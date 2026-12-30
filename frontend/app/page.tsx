import Link from "next/link";
import { ArrowRight, ArrowUpRight, Play, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Preview } from "@/components/preview";
import results from "@/lib/evaluation-results.json";

export default function Home() {
  return (
    <main id="main" className="landing">
      <section className="wrap hero">
        <div>
          <div className="kicker">For freelancers and project teams</div>
          <h1>
            Clarity before
            <br />
            <em>commitment.</em>
          </h1>
          <p className="lede">
            Turn a vague client message into a copy-ready brief. Trace each
            requirement to its exact quote, resolve conflicts and agree on
            what’s included.
          </p>
          <div className="hero-actions">
            <Button asChild size="lg">
              <Link href="/workspace">
                Open workspace <ArrowRight />
              </Link>
            </Button>
            <Button asChild size="lg" variant="outline">
              <Link href="/workspace?example=mobile&run=1">
                <Play /> Try an example
              </Link>
            </Button>
          </div>
          <p className="assurance">
            <ShieldCheck size={16} />
            No sign-up · No saved sessions · Optional AI
          </p>
        </div>
        <Preview />
      </section>
      <section className="method">
        <div className="wrap feature-split">
          <div>
            <div className="kicker">How it works</div>
            <h2>
              “As soon as possible”
              <br />
              isn’t a deadline.
            </h2>
            <p>
              A few words can hide weeks of extra work. Separate a firm
              commitment from a preference before the project starts.
            </p>
          </div>
          <ol>
            {[
              [
                "Read the evidence",
                "Paste an email or chat. Select a finding to highlight the precise passage it came from.",
              ],
              [
                "Resolve the open questions",
                "Spot conflicting terms. Copy the questions, enter each reply separately and approve what changes.",
              ],
              [
                "Hand over a clear brief",
                "Review deliverables, exclusions and open decisions. Edit the draft, copy it or save a PDF.",
              ],
            ].map(([title, detail], i) => (
              <li key={title}>
                <span>0{i + 1}</span>
                <div>
                  <h3>{title}</h3>
                  <p>{detail}</p>
                </div>
              </li>
            ))}
          </ol>
        </div>
      </section>
      <section className="wrap feature-split trust">
        <div>
          <div className="kicker">Your decisions</div>
          <h2>Keep the original intact.</h2>
          <p>
            BriefReady processes text on the server without saving a session.
            Only opt in if the submitted text can go to Groq under its retention
            policies. Leave out confidential information.
          </p>
        </div>
        <div>
          <div className="kicker">Technical evaluation</div>
          <h2>{results.locked.counts.offsets} verified source spans.</h2>
          <p>
            In {results.locked.n} synthetic requests on the first locked run,
            every extracted quotation matched its source location. Read about
            missed conflicts and the limits of this test.
          </p>
          <Link href="/evaluation">
            Explore the results <ArrowUpRight size={16} />
          </Link>
        </div>
      </section>
      <footer>
        <div className="wrap row-between">
          <h2>What did your client ask for?</h2>
          <Button asChild size="lg">
            <Link href="/workspace">
              Start a brief <ArrowRight />
            </Link>
          </Button>
        </div>
      </footer>
    </main>
  );
}
