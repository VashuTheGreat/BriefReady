import { spawnSync } from "node:child_process";
import { test, expect, type Page } from "@playwright/test";
async function submit(page: Page) {
  await page.getByRole("button", { name: "Analyze request" }).click();
  await expect(page.locator("#review-heading")).toBeVisible();
}
async function capture(page: Page, name: string) {
  await page.evaluate(() => document.fonts.ready);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
  await page.screenshot({
    path: "test-results/" + name + ".png",
    fullPage: true,
  });
}
for (const width of [1440, 390, 320, 820]) {
  test("Responsive layout " + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: /Clarity before/ }),
    ).toBeVisible();
    await capture(page, "home-" + width);
    await page.getByRole("link", { name: "Try an example" }).click();
    await expect(page.locator("#review-heading")).toBeVisible();
    await expect(page.getByText(/Rules ·/)).toBeVisible();
    await capture(page, "review-" + width);
    await page.getByRole("tab", { name: "Questions" }).click();
    await expect(
      page.getByRole("heading", { name: "Client questions" }),
    ).toBeVisible();
    await page.goto("/workspace");
    await expect(page.getByLabel("Client message")).toBeVisible();
    await capture(page, "workspace-" + width);
    await page.getByRole("link", { name: "Evaluation" }).click();
    await expect(page.getByText("Human research pending")).toBeVisible();
    await capture(page, "evaluation-" + width);
  });
}
test("Example highlights, decisions, tasks, questions and clipboard", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page.getByRole("button", { name: /Product launch/ }).click();
  await submit(page);
  await page
    .getByRole("button", { name: /^three social posts/ })
    .press("Enter");
  await expect(page.locator(".original mark")).toHaveText("three social posts");
  await page.getByRole("checkbox").first().click();
  await expect(page.getByText("1 / 2")).toBeVisible();
  await page.getByLabel("Confirm Please write a launch email").click();
  await expect(page.getByText("Reviewed")).toBeVisible();
  await page.getByLabel("Reject three social posts").click();
  await expect(page.getByText("1 / 1")).toBeVisible();
  await page.getByLabel("Edit Please write a launch email").click();
  await page.getByLabel("Your decision").fill("Approved launch copy");
  await page.getByText("Confirm decision").click();
  await expect(page.getByText(/Human decision/)).toBeVisible();
  await page.getByRole("tab", { name: "Questions" }).click();
  await page.locator("textarea").first().fill("Which readers?");
  await page.getByRole("button", { name: "Copy questions" }).click();
  await expect
    .poll(() => page.evaluate(() => navigator.clipboard.readText()))
    .toContain("Which readers?");
  await page.getByRole("tab", { name: "Brief" }).click();
  const brief = page.getByLabel("Project brief", { exact: true });
  await expect(brief).toHaveValue(/Approved launch copy/);
  await expect(brief).not.toHaveValue(/three social posts/);
  await brief.fill("Final reviewed brief");
  await page.getByText("Approve brief", { exact: true }).click();
  await page.getByRole("button", { name: "Copy brief" }).click();
  await expect
    .poll(() => page.evaluate(() => navigator.clipboard.readText()))
    .toBe("Final reviewed brief\n\nDeliverables\n☐ Approved launch copy");
});
test("Conflict resolution", async ({ page }) => {
  await page.goto("/workspace?example=mobile");
  await submit(page);
  await expect(page.getByText("Scope conflict")).toBeVisible();
  await capture(page, "conflict");
  await page.getByText("Resolve conflict").click();
  await page.getByLabel("Your decision").fill("Deliver within 30 days");
  await page.getByText("Confirm decision").click();
  await expect(page.getByText("Scope conflict")).toHaveCount(0);
  await expect(
    page.getByText("Deliver within 30 days", { exact: true }),
  ).toBeVisible();
  await expect(page.getByRole("checkbox")).toHaveCount(2);
});
test("Custom API review, no transmission before submit, validation, consent and reset", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST" || r.url().includes("/api/"))
      requests.push(r.url());
  });
  await page.goto("/workspace");
  const input = page.getByLabel("Client message");
  const review = page.getByRole("button", { name: "Analyze request" });
  await expect(page.getByRole("checkbox")).not.toBeChecked();
  await review.click();
  await expect(page.getByText(/Paste a client request/)).toBeVisible();
  await input.fill("x".repeat(20001));
  await review.click();
  await expect(page.getByText(/Shorten your request/)).toBeVisible();
  await page.getByRole("button", { name: "Reset" }).click();
  await expect(input).toHaveValue("");
  await input.fill("My custom brief 🚀");
  await page.getByRole("checkbox").click();
  expect(requests).toEqual([]);
  await review.click();
  await expect(page.getByText(/Rules fallback ·/)).toBeVisible();
  await page.getByRole("button", { name: "Add", exact: true }).click();
  await page.getByLabel("Your decision").fill("Optional launch");
  await page.getByRole("combobox", { name: "Scope" }).selectOption("optional");
  await page.getByText("Confirm decision").click();
  await expect(
    page.getByText("Optional launch", { exact: true }),
  ).toBeVisible();
  await expect(page.getByText("0 / 0")).toBeVisible();
  expect(requests.map((url) => new URL(url).pathname)).toEqual([
    "/api/v2/analyze",
  ]);
});
test("Clipboard denial gives a manual recovery and preserves draft edits", async ({
  page,
}) => {
  await page.addInitScript(() =>
    Object.defineProperty(navigator, "clipboard", {
      value: {
        writeText: async () => {
          throw Error("Permission denied");
        },
      },
    }),
  );
  await page.goto("/workspace?example=cafe");
  await submit(page);
  await page.getByRole("tab", { name: "Brief" }).click();
  await page
    .getByLabel("Project brief", { exact: true })
    .fill("Edited project brief");
  await page.getByText("Approve brief", { exact: true }).click();
  await page.getByRole("button", { name: "Copy brief" }).click();
  await expect(page.getByText(/Copy unavailable/)).toBeVisible();
  await page.getByRole("tab", { name: "Requirements" }).click();
  await page.getByLabel("Reject Please include a contact form").click();
  await page.getByRole("tab", { name: "Brief" }).click();
  await expect(page.getByLabel("Project brief", { exact: true })).toHaveValue(
    "Edited project brief",
  );
  await expect(page.getByText(/Requirements changed/)).toBeVisible();
});

test("Separate client answer, explicit approval and original evidence", async ({
  page,
}) => {
  const bodies: Record<string, unknown>[] = [];
  page.on("request", (r) => {
    if (r.url().endsWith("/api/v2/analyze")) bodies.push(r.postDataJSON());
  });
  await page.goto("/workspace");
  const original =
    "🚀\nBuild an Android app. Deliver within 7 days. The deadline is 30 days.";
  await page.getByLabel("Client message").fill(original);
  await page.getByRole("checkbox").click();
  await submit(page);
  await page.getByRole("tab", { name: "Questions" }).click();
  await page.getByText("Enter client answer").first().click();
  const answer = "Deliver within 21 days.";
  await page.getByLabel("Answer 1", { exact: true }).fill(answer);
  await expect(
    page.getByLabel("Allow Groq AI review").first(),
  ).not.toBeChecked();
  await page.getByRole("button", { name: "Analyze answer" }).click();
  await expect(page.getByText(/Answer review · Rules/)).toBeVisible();
  expect(bodies).toHaveLength(2);
  expect(bodies[1]).toMatchObject({
    client_message: answer,
    ai_consent: false,
  });
  await page.getByRole("tab", { name: "Requirements" }).click();
  await expect(page.getByText("Scope conflict")).toBeVisible();
  await page.getByRole("tab", { name: "Questions" }).click();
  await page.getByText("Review decision").click();
  await expect(page.getByLabel("Your decision")).toHaveValue(answer);
  await page.getByRole("combobox", { name: "Scope" }).selectOption("required");
  await page.getByText("Confirm decision").click();
  await expect(page.getByText(/Reviewed answer ·/)).toBeVisible();
  await page.getByRole("tab", { name: "Requirements" }).click();
  await expect(page.getByText("Scope conflict")).toHaveCount(0);
  await expect(page.getByText(/Human decision · required/)).toBeVisible();
  await page.getByText(/Original evidence/).click();
  await page
    .getByRole("button", { name: "Deliver within 7 days", exact: true })
    .click();
  await expect(page.locator(".original mark")).toHaveText(
    "Deliver within 7 days",
  );
  expect(await page.locator(".original").textContent()).toBe(original);
  await page.getByRole("tab", { name: "Brief" }).click();
  const brief = page.getByLabel("Project brief", { exact: true });
  await expect(brief).toHaveValue(/21 days.*human decision/);
  await expect(brief).not.toHaveValue(/7 days|30 days/);
});

test("API failure, cancellation and retry preserve input without a sample fallback", async ({
  page,
}) => {
  await page.goto("/workspace");
  const message = "Design a museum poster.";
  await page.getByLabel("Client message").fill(message);
  const url = "**/api/v2/analyze";
  await page.route(url, (r) => r.fulfill({ status: 503 }), { times: 1 });
  await page.getByText("Analyze request").click();
  await expect(page.locator("form").getByRole("alert")).toContainText(
    "unavailable",
  );
  await page.route(
    url,
    async (r) => {
      await new Promise((resolve) => setTimeout(resolve, 600));
      await r.continue();
    },
    { times: 1 },
  );
  await page.getByText("Retry analysis").click();
  await page.getByText("Cancel analysis").click();
  await expect(page.getByLabel("Client message")).toHaveValue(message);
  await page.getByText("Retry analysis").click();
  await expect(page.locator("#review-heading")).toHaveText("Design");
});

test("Unicode evidence and scope filtering", async ({ page }) => {
  await page.goto("/workspace");
  const message =
    "🚀 Café\nBuild a website without authentication. Add analytics only if approved.";
  await page.getByLabel("Client message").fill(message);
  await submit(page);
  await page.getByRole("button", { name: /^without authentication/ }).click();
  await expect(page.locator(".original mark")).toHaveText(
    "without authentication",
  );
  await expect(page.locator(".task")).toHaveCount(1);
  await expect(page.locator(".task")).toHaveText("Build a website");
  await expect(page.getByText(/conditional ·/)).toBeVisible();
  await page.getByRole("tab", { name: "Brief" }).click();
  await expect(page.getByLabel("Project brief", { exact: true })).toHaveValue(
    /Excluded scope\n- without authentication/,
  );
});
test("All category hints reach FastAPI and show actual category-specific gaps", async ({
  page,
}) => {
  const gaps = [
    "Site structure",
    "Target platforms",
    "User roles",
    "Data sources",
    "Delivery formats",
    "Target audience",
    "Process owner",
    "Intended outcome",
  ];
  for (const [index, gap] of gaps.entries()) {
    await page.goto("/workspace");
    await page.getByLabel("Project category").selectOption({ index });
    await page.getByLabel("Client message").fill("Create a project plan.");
    await submit(page);
    await expect(
      page.locator(".missing").getByText(gap, { exact: true }),
    ).toBeVisible();
  }
});
test("Print includes edited brief and current checklist only", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page
    .getByLabel("Client message")
    .fill("Build a website. Include login. Budget is $500.");
  await submit(page);
  await page.locator(".task").first().click();
  await page.getByRole("tab", { name: "Questions" }).click();
  await page.getByText("Enter client answer").first().click();
  await page
    .getByLabel("Answer 1", { exact: true })
    .fill("Private synthetic note");
  await page.getByRole("tab", { name: "Brief" }).click();
  await page
    .getByLabel("Project brief", { exact: true })
    .fill("Reviewed website brief");
  await page.evaluate(() => {
    window.print = () => (document.body.dataset.print = "called");
  });
  await page.getByText("Approve brief", { exact: true }).click();
  await page.getByRole("button", { name: "Print / Save as PDF" }).click();
  await expect(page.locator("body")).toHaveAttribute("data-print", "called");
  await page.emulateMedia({ media: "print" });
  await expect(page.locator(".brief-print")).toBeVisible();
  await expect(page.locator(".review-grid")).toBeHidden();
  const text = await page.locator("body").innerText();
  expect(text).toContain("Reviewed website brief");
  expect(text).toContain("☑ Build a website");
  expect(text).toContain("☐ Include login");
  expect(text).not.toMatch(/Private synthetic note|Budget is|Original request/);
  const pdf = await page.pdf({
    path: "tests/artifacts/edited.pdf",
    format: "A4",
  });
  expect(pdf.subarray(0, 4).toString()).toBe("%PDF");
});
test("Human deliverable approval updates checklist while preserving edited draft", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page.getByLabel("Client message").fill("Budget is $500.");
  await submit(page);
  await page.getByRole("tab", { name: "Brief" }).click();
  const brief = page.getByLabel("Project brief", { exact: true });
  await brief.fill("Custom draft");
  await page.getByRole("tab", { name: "Questions" }).click();
  await page.getByText("Enter client answer").first().click();
  await page.getByLabel("Answer 1", { exact: true }).fill("Design a logo");
  await page.getByText("Analyze answer", { exact: true }).first().click();
  await page.getByText("Review decision").click();
  await expect(page.getByText("Confirm decision")).toBeDisabled();
  await page.getByRole("combobox", { name: "Scope" }).selectOption("required");
  await page.getByText("Confirm decision").click();
  await expect(page.locator(".task")).toHaveText("Design a logo");
  await page.getByRole("tab", { name: "Brief" }).click();
  await expect(brief).toHaveValue("Custom draft");
  await page.getByText("Compare updated draft").click();
  await expect(page.locator(".results details[open] p").last()).toContainText(
    "Design a logo (human decision)",
  );
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByText("Rebuild draft").click();
  await expect(brief).toHaveValue(/Design a logo \(human decision\)/);
});

test("Keyboard preview, one real example and manual document preview", async ({
  page,
}) => {
  const consents: boolean[] = [];
  page.on("request", (req) => {
    if (req.url().endsWith("/api/v2/analyze"))
      consents.push(req.postDataJSON().ai_consent);
  });
  await page.goto("/");
  await page.getByRole("button", { name: /Confirmed Website/ }).press("Enter");
  await expect(page.locator("mark.green")).toContainText("online menu");
  await page.getByRole("button", { name: "Draft brief" }).press("Space");
  await expect(page.locator(".extract")).toContainText("Design references");
  expect(consents).toEqual([]);
  await page.getByRole("link", { name: "Try an example" }).press("Enter");
  await page.locator("#review-heading").waitFor();
  await page.getByRole("button", { name: /Finalize/ }).press("Enter");
  const draft = page.getByLabel("Project brief", { exact: true });
  await draft.fill("Revised scope\nMenu for the café");
  await page.getByRole("button", { name: "Preview document" }).press("Enter");
  await expect(page.locator(".results .document-text")).toContainText(
    "Menu for the café",
  );
  await page.getByRole("button", { name: "Return to editor" }).press("Enter");
  await expect(draft).toHaveValue("Revised scope\nMenu for the café");
  expect(consents).toEqual([false]);
});

test("Fresh judge journey with two rules-only requests", async ({ page }) => {
  const consent: boolean[] = [];
  page.on("request", (req) => {
    if (req.url().endsWith("/api/v2/analyze"))
      consent.push(req.postDataJSON().ai_consent);
  });
  const start = performance.now();
  await page.goto("/");
  await page.getByRole("link", { name: "Try an example" }).click();
  await expect(page.getByText(/Rules ·/)).toBeVisible();
  await page
    .locator(".requirement > button")
    .filter({ hasText: "intuitive" })
    .click();
  await expect(page.locator(".original mark")).toHaveText("intuitive");
  await page.getByRole("tab", { name: "Questions" }).click();
  const index = await page
    .locator(".question .field textarea")
    .evaluateAll((nodes) =>
      nodes.findIndex((el) =>
        (el as HTMLTextAreaElement).value.includes("statement about deadline"),
      ),
    );
  expect(index).toBeGreaterThanOrEqual(0);
  const question = page.locator(".question").nth(index);
  await question.getByText("Enter client answer").click();
  await question.getByLabel(/Answer \d/).fill("Deliver by July 19.");
  await expect(question.getByRole("checkbox")).not.toBeChecked();
  await question.getByText("Analyze answer").click();
  await expect(question.getByText("Answer review · Rules")).toBeVisible();
  await question.getByText("Review decision").click();
  await page.getByRole("combobox", { name: "Scope" }).selectOption("required");
  await page.getByText("Confirm decision").click();
  await page.getByRole("tab", { name: "Brief" }).click();
  const draft = await page
    .getByLabel("Project brief", { exact: true })
    .inputValue();
  expect(draft).toMatch(/July 19.*human decision/);
  await page.getByText("Approve brief", { exact: true }).click();
  await page.getByRole("button", { name: "Copy brief" }).click();
  await expect
    .poll(() => page.evaluate(() => navigator.clipboard.readText()))
    .toContain(draft);
  await page.getByRole("link", { name: "Evaluation" }).click();
  await expect(page.getByText("Where rules fall short")).toBeVisible();
  expect(consent).toEqual([false, false]);
  console.log(
    "Automated judge journey (ms)",
    Math.round(performance.now() - start),
  );
});

test("Checklist separates requested features and leaves tone open", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page
    .getByLabel("Client message")
    .fill(
      "Build a bilingual website with a searchable archive. Make the voice friendly.",
    );
  await submit(page);
  await expect(page.locator(".task-sheet .task")).toHaveText([
    "Build a bilingual website",
    "a searchable archive",
  ]);
  await page
    .locator(".requirement > button")
    .filter({ hasText: "friendly" })
    .click();
  await expect(page.locator(".original mark")).toHaveText("friendly");
  await page.getByRole("tab", { name: "Brief" }).click();
  const brief = await page
    .getByLabel("Project brief", { exact: true })
    .inputValue();
  expect(brief.split("Open decisions")[0]).not.toContain("friendly");
  expect(brief).toContain("Open decisions — To be confirmed\n- friendly");
});

test("Rejection locks manual copy, preview export and native printing", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page
    .getByLabel("Client message")
    .fill("Build a website. Include login.");
  await submit(page);
  const tab = page.getByRole("tab", { name: "Brief" });
  await tab.click();
  const editor = page.getByLabel("Project brief", { exact: true });
  const approve = page.getByText("Approve brief", { exact: true });
  const copy = page.getByRole("button", { name: "Copy brief" });
  await editor.fill((await editor.inputValue()) + "\nPrepared for review");
  await expect(copy).toBeDisabled();
  await approve.click();
  await expect(copy).toBeEnabled();
  await page.getByRole("tab", { name: "Requirements" }).click();
  await page.getByLabel("Reject Include login").click();
  await tab.click();
  await expect(editor).toHaveValue(/Prepared for review/);
  await expect(approve).toBeDisabled();
  await expect(copy).toBeDisabled();
  await expect(page.getByText("Print / Save as PDF")).toBeDisabled();
  await page.evaluate(() => navigator.clipboard.writeText("unchanged"));
  await editor.selectText();
  await page.keyboard.press("Control+c");
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
    "unchanged",
  );
  await page.getByText("Preview document").click();
  await page.emulateMedia({ media: "print" });
  await expect(page.locator("body")).toContainText("Printing locked");
  expect(await page.locator("body").innerText()).not.toContain("Include login");
  await page.pdf({ path: "tests/artifacts/locked.pdf" });
  await page.emulateMedia({ media: "screen" });
  await page.getByText("Return to editor").click();
  await editor.fill((await editor.inputValue()).replace("- Include login", ""));
  await expect(approve).toBeDisabled();
  await page.getByText("Compare updated draft").click();
  await approve.click();
  await copy.click();
  await expect
    .poll(() => page.evaluate(() => navigator.clipboard.readText()))
    .not.toContain("Include login");
  await page.locator(".task").first().click();
  await expect(copy).toBeDisabled();
  await editor.fill(
    "Project overview — Delivery\n\nConfirmed scope\n" +
      "- Reviewed work\n".repeat(150) +
      "Final paragraph",
  );
  await approve.click();
  await page.emulateMedia({ media: "print" });
  await expect(page.locator(".review-grid")).toBeHidden();
  await expect(page.locator(".brief-print")).toContainText("Final paragraph");
  const long = await page.pdf({
    path: "tests/artifacts/long.pdf",
    format: "A4",
  });
  const rendered = spawnSync("pdftotext", ["-", "-"], {
    input: long,
    encoding: "utf8",
  });
  if (!rendered.error) {
    expect(rendered.status).toBe(0);
    expect(rendered.stdout.match(/Reviewed work/g)).toHaveLength(150);
    expect(rendered.stdout).toContain("Final paragraph");
    expect(rendered.stdout).not.toMatch(
      /Include login|Original request|Rebuild draft/,
    );
  }
});
test("Select a supported alternative without automatic approval", async ({
  page,
}) => {
  await page.goto("/workspace?example=mobile&run=1");
  await page.getByText("Resolve conflict").click();
  await page.locator(".alternative").last().click();
  await expect(page.getByLabel("Your decision")).toHaveValue(/30 days/);
  await page.keyboard.press("Escape");
  await expect(page.getByText("Scope conflict")).toBeVisible();
  await page.getByText("Resolve conflict").click();
  await page.locator(".alternative").last().click();
  await page.getByText("Confirm decision").click();
  await expect(page.getByText(/No active conflicts/)).toBeVisible();
  await page.getByRole("button", { name: /^\d+ missing/ }).click();
  await expect(page.locator(".group-list.confirmed")).toHaveCount(0);
});

test("Two approved answers stay separate at 200 percent text zoom", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/workspace?example=mobile&run=1");
  await page.locator("#review-heading").waitFor();
  await page.evaluate(() => (document.documentElement.style.fontSize = "200%"));
  await page.getByRole("tab", { name: "Questions" }).click();
  for (const [match, answer] of [
    [/deadline/, "Deliver within 19 days."],
    [/budget/, "Budget is £730."],
  ] as const) {
    const ix = await page
      .locator(".question .field textarea")
      .evaluateAll(
        (nodes, pattern) =>
          nodes.findIndex((n) =>
            new RegExp(pattern, "i").test((n as HTMLTextAreaElement).value),
          ),
        match.source,
      );
    expect(ix).toBeGreaterThanOrEqual(0);
    const q = page.locator(".question").nth(ix);
    await q.getByText("Enter client answer").click();
    await q.getByLabel(/Answer \d/).fill(answer);
    await q.getByText("Analyze answer").click();
    await q.getByText("Review decision").click();
    await page
      .getByRole("combobox", { name: "Scope" })
      .selectOption("required");
    await page.getByText("Confirm decision").click();
  }
  await expect(page.getByText(/Reviewed answer ·/)).toHaveCount(2);
  await page.getByRole("tab", { name: "Brief" }).click();
  const value = await page
    .getByLabel("Project brief", { exact: true })
    .inputValue();
  expect(value).toContain("19 days.");
  expect(value).toContain("£730.");
  expect(value).not.toMatch(/7 days|30 days/);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(1280);
});

test("Mobile evidence returns to the finding and surfaces the reviewed answer", async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 740 });
  await page.goto("/workspace?example=mobile&run=1");
  const quote = page
    .locator(".requirement > button")
    .filter({ hasText: "live order tracking" });
  await quote.click();
  await expect(page.locator(".original mark")).toBeInViewport();
  const back = page.getByRole("button", { name: "Back to finding" });
  await expect(back).toBeFocused();
  await back.press("Enter");
  await expect(quote).toBeFocused();
  await page.getByRole("tab", { name: "Questions" }).click();
  const q = page.locator(".question").first();
  await q.getByText("Enter client answer").click();
  await q
    .getByLabel("Answer 1", { exact: true })
    .fill("Delivery within 21 days.");
  await q.getByText("Analyze answer").click();
  await expect(q.getByText("Review decision")).toBeInViewport({ ratio: 0.95 });
  await page.goto("/evaluation");
  await page.locator(".breakdown > summary").press("Enter");
  await expect(page.locator(".metrics meter")).toHaveCount(10);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(375);
});

test("Wrapped feature evidence stays exact in review and readable in exports", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page
    .getByLabel("Client message")
    .fill(
      "Build an Android app with live\norder tracking, restaurant listings and online payments.\nBudget ₹80,000.\nWe initially requested delivery within 15 days,\nbut the final deadline must be confirmed.",
    );
  await page.getByRole("checkbox").click();
  await submit(page);
  await page
    .getByRole("button", { name: /^live order tracking/ })
    .first()
    .click();
  await expect(page.locator(".original mark")).toHaveText(
    "live order tracking",
  );
  expect(await page.locator(".original mark").textContent()).toBe(
    "live\norder tracking",
  );
  await expect(page.getByRole("checkbox")).toHaveCount(4);
  await page.getByRole("checkbox").first().click();
  await page.getByRole("tab", { name: "Brief" }).click();
  const brief = page.getByLabel("Project brief", { exact: true });
  await expect(brief).toHaveValue(
    /- live order tracking\n- restaurant listings\n- online payments/,
  );
  await expect(brief).not.toHaveValue(/\nSchedule\n/);
  await page.getByText("Approve brief", { exact: true }).click();
  await page.getByRole("button", { name: "Copy brief" }).click();
  await expect
    .poll(() => page.evaluate(() => navigator.clipboard.readText()))
    .toContain(
      "☐ live order tracking\n☐ restaurant listings\n☐ online payments",
    );
});
