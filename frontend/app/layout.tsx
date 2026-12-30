import type { Metadata } from "next";
import "@fontsource-variable/geist/index.css";
import "@fontsource/instrument-serif/latin-400.css";
import "@fontsource/instrument-serif/latin-400-italic.css";
import "./globals.css";
import { Header } from "@/components/header";
export const dynamic = "force-dynamic";
export const metadata: Metadata = {
  title: {
    default: "BriefReady — Clarity before commitment.",
    template: "%s · BriefReady",
  },
  description:
    "Turn client requests into editable project briefs. Verify source quotes, resolve scope questions and export a reviewed document.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a
          href="#main"
          className="sr-only focus:not-sr-only focus:absolute bg-white p-3 z-50"
        >
          Skip to content
        </a>
        <Header />
        {children}
      </body>
    </html>
  );
}
