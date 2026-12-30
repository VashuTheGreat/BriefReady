import { Suspense } from "react";
import { Workspace } from "@/components/workspace";
export const metadata = { title: "Workspace" };
export default function Page() {
  return (
    <main id="main" className="wrap work">
      <Suspense fallback={<p role="status">Loading workspace…</p>}>
        <Workspace />
      </Suspense>
    </main>
  );
}
