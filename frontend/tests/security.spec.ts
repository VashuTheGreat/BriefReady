import { test, expect, request as http } from "@playwright/test";

const backend = "http://127.0.0.1:8197";
const authorization = "Bearer " + "b".repeat(64);
const api = "/api/v2/analyze";
test("Real backend inventory excludes legacy routes and interactive docs", async ({
  request,
}) => {
  const headers = { authorization };
  const schema = await (
    await request.get(backend + "/openapi.json", { headers })
  ).json();
  expect(Object.keys(schema.paths).sort()).toEqual([
    "/api/v1/categories/",
    api,
    "/health",
  ]);
  for (const [method, path] of [
    ["GET", "/api/v1/sessions/"],
    ["POST", "/api/v1/sessions/"],
    ["GET", "/api/v1/sessions/example"],
    ["PATCH", "/api/v1/sessions/example"],
    ["POST", "/api/v1/analyze"],
    ["GET", "/docs"],
    ["GET", "/docs/oauth2-redirect"],
    ["GET", "/redoc"],
  ]) {
    const result = await request.fetch(backend + path, { method, headers });
    expect(result.status(), method + " " + path).toBe(404);
  }
  expect((await request.get(backend + "/health")).status()).toBe(200);
  expect(
    (
      await (
        await request.get(backend + "/api/v1/categories/", { headers })
      ).json()
    ).category,
  ).toHaveLength(8);
});
test("Production headers, nonces and safe API failures on both hops", async ({
  request,
}) => {
  const nonces = new Set<string>();
  for (const path of ["/", "/workspace", "/evaluation", "/workspace"]) {
    const response = await request.get(path);
    const headers = response.headers();
    expect(headers["x-frame-options"]).toBe("DENY");
    expect(headers["referrer-policy"]).toBe("no-referrer");
    expect(headers["permissions-policy"]).toContain("camera=()");
    expect(headers["strict-transport-security"]).toBeUndefined();
    const policy = headers["content-security-policy"];
    expect(policy).toContain("frame-ancestors 'none'");
    const nonce = policy.match(/'nonce-([^']+)'/)?.[1];
    expect(nonce).toBeTruthy();
    expect(await response.text()).toContain('nonce="' + nonce + '"');
    nonces.add(nonce!);
  }
  expect(nonces.size).toBe(4);
  const direct = await http.newContext({ extraHTTPHeaders: { authorization } });
  for (const url of [api, backend + api]) {
    const client = url === api ? request : direct;
    const ok = await client.post(url, {
      data: { client_message: "Build a website." },
    });
    expect(ok.status()).toBe(200);
    expect(ok.headers()["cache-control"]).toContain("no-store");
    expect(ok.headers()["x-content-type-options"]).toBe("nosniff");
    expect(ok.headers()["content-security-policy"]).toContain(
      "default-src 'none'",
    );
    expect(ok.headers()["access-control-allow-origin"]).toBeUndefined();
    const invalid = await client.post(url, {
      data: { client_message: "synthetic-private-marker", ai_consent: 1 },
    });
    expect(invalid.status()).toBe(422);
    expect(await invalid.text()).not.toContain("synthetic-private-marker");
    expect(invalid.headers()["cache-control"]).toContain("no-store");
    expect(
      (
        await client.post(url, {
          headers: { "Content-Type": "application/json" },
          data: "x".repeat(262145),
        })
      ).status(),
    ).toBe(413);
    const ambiguous = await client.post(url, {
      headers: { "Content-Type": "application/json" },
      data: '{"client_message":"synthetic","ai_consent":false,"ai_consent":true}',
    });
    expect(ambiguous.status()).toBe(422);
    expect((await client.get(url)).status()).toBe(405);
  }
  await direct.dispose();
});
test("Direct analysis is denied while the proxy supplies its own credentials", async ({
  request,
}) => {
  const options = {
    headers: { authorization: "Bearer invalid" },
    data: { client_message: "Design a poster." },
  };
  expect((await request.post(backend + api, options)).status()).toBe(401);
  expect((await request.post(backend + api)).status()).toBe(401);
  const result = await request.post(api, options);
  expect(result.status()).toBe(200);
  expect(await result.text()).not.toContain(authorization);
});
test("Client markup is inert and not stored in browser storage", async ({
  page,
}) => {
  await page.goto("/workspace");
  const value =
    'Build a website. <script>window.syntheticMarker=true</script> <img src=x onerror="window.syntheticMarker=true">';
  await page.getByLabel("Client message").fill(value);
  await page.getByText("Analyze request").click();
  await expect(page.locator(".original")).toHaveText(value);
  await expect(
    page.locator(".review-grid script, .review-grid img"),
  ).toHaveCount(0);
  expect(
    await page.evaluate(() => [
      "syntheticMarker" in window,
      JSON.stringify([localStorage, sessionStorage]).includes(
        "syntheticMarker",
      ),
      document.cookie.includes("syntheticMarker"),
    ]),
  ).toEqual([false, false, false]);
  await page.reload();
  await expect(page.getByLabel("Client message")).toHaveValue("");
});
