import { useCallback, useEffect, useRef, useState } from "react";
import { analyze, AnalysisError } from "@/lib/api";
import type { AnalysisRequest, Analysis } from "@/lib/contract";

export const modes = {
  rules: "Rules",
  ai_assisted: "AI-assisted",
  rules_fallback: "Rules fallback",
};
export function useAnalysis() {
  const active = useRef<AbortController | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  useEffect(
    () => () => {
      active.current?.abort();
      active.current = null;
    },
    [],
  );
  function cancel() {
    active.current?.abort();
    active.current = null;
    setBusy(false);
    setError("Stopped waiting for analysis. You can retry.");
  }
  const run = useCallback(async function run(
    request: AnalysisRequest,
    done: (result: Analysis) => void,
  ) {
    if (active.current) return;
    const controller = new AbortController();
    active.current = controller;
    setBusy(true);
    setError("");
    try {
      const result = await analyze(request, controller.signal);
      if (active.current === controller) done(result);
    } catch (e) {
      if (active.current === controller)
        setError(
          e instanceof AnalysisError
            ? e.message
            : "Analysis unavailable or invalid. Check your connection and retry.",
        );
    } finally {
      if (active.current === controller) {
        active.current = null;
        setBusy(false);
      }
    }
  }, []);
  return { busy, error, setError, cancel, run };
}
