import {
  requestSchema,
  responseSchema,
  type AnalysisRequest,
  type Analysis,
} from "./contract";

export class AnalysisError extends Error {}

export async function analyze(
  request: AnalysisRequest,
  signal?: AbortSignal,
): Promise<Analysis> {
  const body = requestSchema.parse(request);
  const response = await fetch("/api/v2/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal: signal
      ? AbortSignal.any([signal, AbortSignal.timeout(125_000)])
      : AbortSignal.timeout(125_000),
    cache: "no-store",
    credentials: "omit",
    redirect: "error",
  });
  if (response.status === 429) {
    const delay = response.headers.get("Retry-After") ?? "";
    throw new AnalysisError(
      /^\d{1,3}$/.test(delay)
        ? `Too many requests. Retry in ${delay} seconds.`
        : "Too many requests. Please wait and retry.",
    );
  }
  if (response.status === 413)
    throw new AnalysisError("Message too large. Shorten it and retry.");
  if (response.status === 504)
    throw new AnalysisError("Analysis timed out. Please retry.");
  if (response.status === 422)
    throw new AnalysisError("Check your message and category before retrying.");
  if (!response.ok)
    throw new Error("Analysis is unavailable. Please try again.");
  const parsed = responseSchema.safeParse(await response.json());
  if (
    !parsed.success ||
    parsed.data.original_text !== body.client_message ||
    (!body.ai_consent && parsed.data.processing_mode !== "rules")
  )
    throw new Error("Analysis did not match the request.");
  return parsed.data;
}
