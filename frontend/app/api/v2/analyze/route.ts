// Forward only stateless analysis. No cookies, auth headers or legacy routes.
export async function POST(request: Request) {
  if (request.headers.get("content-type")?.split(";")[0] !== "application/json")
    return new Response(null, { status: 415 });
  try {
    const url = new URL(
      "/api/v2/analyze",
      process.env.BRIEFREADY_API_ORIGIN || "http://127.0.0.1:8000",
    );
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: await request.text(),
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(16000)]),
      redirect: "error",
      cache: "no-store",
    });
    if (!response.ok) return new Response(null, { status: response.status });
    return new Response(response.body, {
      headers: {
        "Content-Type": "application/json",
        "Cache-Control": "no-store",
      },
    });
  } catch {
    return new Response(null, { status: 503 });
  }
}
