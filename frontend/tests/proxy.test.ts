import assert from "node:assert/strict";
import test from "node:test";
import { POST } from "../app/api/v2/analyze/route";
import { examples } from "./fixtures";
import { analyze } from "../lib/api";

const testSecret = "a".repeat(64);
const sample = examples[0];
const body = JSON.stringify({
  client_message: sample.original_text,
  ai_consent: false,
});
function request(text = body, headers: Record<string, string> = {}) {
  return new Request(
    "https://ui.example/api/v2/analyze?url=https://untrusted.example",
    {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers },
      body: text,
    },
  );
}
test("Fixed upstream, strict request, no inherited cookies or forwarding headers", async (t) => {
  t.mock.property(process, "env", {
    ...process.env,
    BRIEFREADY_PROXY_SECRET: testSecret,
    BRIEFREADY_API_ORIGIN: "https://api.example",
  });
  const upstream = t.mock.method(
    globalThis,
    "fetch",
    async (url: URL, options: RequestInit) => {
      assert.equal(url.href, "https://api.example/api/v2/analyze");
      assert.equal(options.credentials, "omit");
      assert.equal(options.cache, "no-store");
      assert.equal(options.redirect, "error");
      assert.deepEqual(options.headers, {
        "Content-Type": "application/json",
        Authorization: `Bearer ${testSecret}`,
      });
      assert.equal(JSON.parse(String(options.body)).ai_consent, false);
      return Response.json(sample, {
        headers: { "Set-Cookie": "synthetic", "X-Private": "example" },
      });
    },
  );
  const result = await POST(
    request(body, {
      authorization: "synthetic",
      cookie: "synthetic",
      "x-forwarded-for": "192.0.2.1",
      host: "another.example",
    }),
  );
  assert.equal(result.status, 200);
  assert.equal(result.headers.get("cache-control"), "no-store");
  assert.equal(result.headers.has("set-cookie"), false);
  assert.equal(result.headers.has("x-private"), false);
  for (const [req, code] of [
    [request("x".repeat(262145)), 413],
    [request(body, { "content-length": "999999" }), 413],
    [request(body, { "content-type": "text/plain" }), 415],
    [request(body, { "sec-fetch-site": "cross-site" }), 403],
    [request("{"), 400],
    [request('{"client_message":"synthetic","ai_consent":"true"}'), 422],
  ] as const) {
    const rejected = await POST(req);
    assert.equal(rejected.status, code);
    assert.equal(rejected.headers.get("cache-control"), "no-store");
  }
  assert.equal(upstream.mock.callCount(), 1);
});
test("Production rejects missing, insecure and malformed upstream configuration", async (t) => {
  const env: NodeJS.ProcessEnv = {
    ...process.env,
    NODE_ENV: "production",
    BRIEFREADY_LOCAL_TEST: "",
    BRIEFREADY_PROXY_SECRET: testSecret,
    BRIEFREADY_API_ORIGIN: "",
  };
  t.mock.property(process, "env", env);
  const fetch = t.mock.method(globalThis, "fetch", async () =>
    Response.json(sample),
  );
  for (const origin of [
    "",
    "http://127.0.0.1:8000",
    "http://api.example",
    "file:///tmp",
    "https://user@api.example",
    "https://api.example/wrong",
    "https://api.example/?redirect=other",
  ]) {
    env.BRIEFREADY_API_ORIGIN = origin;
    assert.equal((await POST(request())).status, 503);
  }
  env.BRIEFREADY_API_ORIGIN = "https://api.example";
  for (const secret of ["", "short", "z".repeat(64)]) {
    env.BRIEFREADY_PROXY_SECRET = secret;
    assert.equal((await POST(request())).status, 503);
  }
  assert.equal(fetch.mock.callCount(), 0);
});
test("Timeout, upstream errors, unsafe payloads and retry headers are sanitized", async (t) => {
  t.mock.property(process, "env", {
    ...process.env,
    BRIEFREADY_PROXY_SECRET: testSecret,
    BRIEFREADY_API_ORIGIN: "https://api.example",
  });
  const marker = "synthetic-private-marker";
  const queue = [
    () => {
      throw new DOMException(marker, "TimeoutError");
    },
    () => new Response(marker, { status: 500 }),
    () => Response.json({ detail: marker }),
    () =>
      new Response(marker, { status: 429, headers: { "retry-after": "12" } }),
    () =>
      new Response(marker, { status: 429, headers: { "retry-after": marker } }),
  ];
  t.mock.method(globalThis, "fetch", async () => queue.shift()!());
  for (const [status, delay] of [
    [504, null],
    [502, null],
    [502, null],
    [429, "12"],
    [429, "5"],
  ] as const) {
    const response = await POST(request());
    assert.equal(response.status, status);
    assert.equal(response.headers.get("retry-after"), delay);
    assert.equal(response.headers.get("cache-control"), "no-store");
    assert.equal(await response.text(), "");
  }
});
test("Browser client reports a bounded retry delay without server details", async (t) => {
  t.mock.method(
    globalThis,
    "fetch",
    async () =>
      new Response("synthetic", {
        status: 429,
        headers: { "retry-after": "7" },
      }),
  );
  await assert.rejects(
    analyze({ client_message: "Design a logo." }),
    /Retry in 7 seconds/,
  );
});

test("Internal AI review codes stay out of public warnings", async (t) => {
  t.mock.property(process, "env", {
    ...process.env,
    BRIEFREADY_API_ORIGIN: "https://api.example",
    BRIEFREADY_PROXY_SECRET: testSecret,
  });
  for (const code of [
    "partial_clause",
    "provider_limit",
    "timeout",
    "quote_missing",
  ]) {
    const upstream = t.mock.method(globalThis, "fetch", async () =>
      Response.json({
        ...sample,
        processing_mode: "rules_fallback",
        warnings: [`AI review unavailable. Local rules were used (${code}).`],
      }),
    );
    const response = await POST(
      request(
        JSON.stringify({
          client_message: sample.original_text,
          ai_consent: true,
        }),
      ),
    );
    assert.equal(response.status, 200);
    const data = await response.json();
    assert.equal(data.processing_mode, "rules_fallback");
    assert.match(data.warnings[0], /Local rules were used/);
    assert.equal(data.warnings[0].includes(code), false);
    upstream.mock.restore();
  }
});
