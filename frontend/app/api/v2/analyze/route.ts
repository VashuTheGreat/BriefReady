import { requestSchema, responseSchema } from "../../../../lib/contract";

const headers = {
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff",
};
function failure(status: number, retry?: string) {
  return new Response(null, {
    status,
    headers: { ...headers, ...(retry ? { "Retry-After": retry } : {}) },
  });
}
function endpoint() {
  const origin =
    process.env.BRIEFREADY_API_ORIGIN ||
    (process.env.NODE_ENV === "development" ? "http://127.0.0.1:8000" : "");
  const url = new URL(origin);
  const local =
    url.protocol === "http:" &&
    url.hostname === "127.0.0.1" &&
    (process.env.NODE_ENV === "development" ||
      process.env.BRIEFREADY_LOCAL_TEST === "1");
  if (
    (url.protocol !== "https:" && !local) ||
    url.username ||
    url.password ||
    url.search ||
    url.hash ||
    url.pathname !== "/"
  )
    throw new Error("Invalid API origin");
  return new URL("/api/v2/analyze", url);
}
async function readBounded(message: Request | Response, max: number) {
  const length = message.headers.get("content-length");
  if (length !== null && (!/^\d+$/.test(length) || Number(length) > max))
    return null;
  const reader = message.body?.getReader();
  if (!reader) return "";
  const decoder = new TextDecoder("utf-8", { fatal: true });
  let size = 0;
  let text = "";
  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) return text + decoder.decode();
      size += value.byteLength;
      if (size > max) {
        void reader.cancel().catch(() => {});
        return null;
      }
      text += decoder.decode(value, { stream: true });
    }
  } finally {
    reader.releaseLock();
  }
}
export async function POST(request: Request) {
  if (request.headers.get("sec-fetch-site") === "cross-site")
    return failure(403);
  if (
    request.headers.has("content-encoding") ||
    !/^application\/json(?:\s*;\s*charset=(?:utf-8|"utf-8"))?$/i.test(
      request.headers.get("content-type") ?? "",
    )
  )
    return failure(415);
  let input;
  let body;
  try {
    const text = await readBounded(request, 256 * 1024);
    if (text === null) return failure(413);
    const parsed = requestSchema.safeParse(JSON.parse(text));
    if (!parsed.success) return failure(422);
    input = parsed.data;
    // Keep duplicate JSON fields visible to the backend consent check.
    body = text;
  } catch {
    return failure(400);
  }
  try {
    const response = await fetch(endpoint(), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(16000)]),
      redirect: "error",
      cache: "no-store",
      credentials: "omit",
    });
    if (!response.ok) {
      const retry = response.headers.get("retry-after") ?? "";
      if (response.status === 429)
        return failure(429, /^[1-9]\d{0,2}$/.test(retry) ? retry : "5");
      return failure(
        [400, 413, 415, 422].includes(response.status) ? response.status : 502,
      );
    }
    if (
      response.status !== 200 ||
      response.headers.get("content-type")?.split(";")[0] !== "application/json"
    )
      return failure(502);
    const text = await readBounded(response, 2 * 1024 * 1024);
    if (!text) return failure(502);
    const result = responseSchema.safeParse(JSON.parse(text));
    if (
      !result.success ||
      result.data.original_text !== input.client_message ||
      (!input.ai_consent && result.data.processing_mode !== "rules")
    )
      return failure(502);
    return Response.json(result.data, { headers });
  } catch (e) {
    return failure(e instanceof Error && e.name === "TimeoutError" ? 504 : 503);
  }
}
export function OPTIONS() {
  return new Response(null, {
    status: 405,
    headers: { ...headers, Allow: "POST" },
  });
}
