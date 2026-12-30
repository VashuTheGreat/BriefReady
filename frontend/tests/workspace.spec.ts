import { test, expect, type Page } from "@playwright/test";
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
    await expect(page.getByText(/Synthetic example/)).toBeVisible();
    await capture(page, "review-" + width);
    await page.getByRole("tab", { name: "Questions" }).click();
    await expect(
      page.getByRole("heading", { name: "Client questions" }),
    ).toBeVisible();
    await page.goto("/workspace");
    await expect(page.getByLabel("Client message")).toBeVisible();
    await capture(page, "workspace-" + width);
    await page.getByRole("link", { name: "Evaluation" }).click();
    await expect(page.getByText("Results pending")).toBeVisible();
    await capture(page, "evaluation-" + width);
  });
}
test("Example highlights, decisions, tasks, questions and clipboard", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page.getByRole("button", { name: /Product launch/ }).click();
  await page
    .getByRole("button", { name: /^Write three social posts/ })
    .press("Enter");
  await expect(page.locator(".original mark")).toHaveText("three social posts");
  await page.getByRole("checkbox").first().click();
  await expect(page.getByText("1 / 2")).toBeVisible();
  await page.getByLabel("Confirm Write a launch email").click();
  await expect(page.getByText("Reviewed")).toBeVisible();
  await page.getByLabel("Reject Write three social posts").click();
  await expect(page.getByText("1 / 1")).toBeVisible();
  await page.getByLabel("Edit Write a launch email").click();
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
  await page.getByRole("button", { name: "Copy brief" }).click();
  await expect
    .poll(() => page.evaluate(() => navigator.clipboard.readText()))
    .toBe("Final reviewed brief");
});
test("Conflict resolution", async ({ page }) => {
  await page.goto("/workspace?example=mobile");
  await expect(page.getByText("Scope conflict")).toBeVisible();
  await capture(page, "conflict");
  await page.getByText("Resolve conflict").click();
  await page.getByLabel("Your decision").fill("Deliver within 30 days");
  await page.getByText("Confirm decision").click();
  await expect(page.getByText("Scope conflict")).toHaveCount(0);
  await expect(page.getByText("Deliver within 30 days")).toBeVisible();
  await expect(page.getByRole("checkbox")).toHaveCount(2);
});
test("Custom local review, no transmission, validation, consent and reset", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST" || r.url().includes("/api/"))
      requests.push(r.url());
  });
  await page.goto("/workspace");
  const input = page.getByLabel("Client message");
  const review = page.getByRole("button", { name: "Review request" });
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
  await review.click();
  await expect(page.getByText(/Manual review ·/)).toBeVisible();
  await page.getByRole("button", { name: "Add", exact: true }).click();
  await page.getByLabel("Your decision").fill("Optional launch");
  await page.getByRole("combobox", { name: "Scope" }).selectOption("optional");
  await page.getByText("Confirm decision").click();
  await expect(page.getByText("Optional launch")).toBeVisible();
  await expect(page.getByText("0 / 0")).toBeVisible();
  expect(requests).toEqual([]);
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
  await page.getByRole("tab", { name: "Brief" }).click();
  await page
    .getByLabel("Project brief", { exact: true })
    .fill("Edited project brief");
  await page.getByRole("button", { name: "Copy brief" }).click();
  await expect(page.getByText(/Copy unavailable/)).toBeVisible();
  await page.getByRole("tab", { name: "Requirements" }).click();
  await page.getByLabel("Reject Add a contact form").click();
  await page.getByRole("tab", { name: "Brief" }).click();
  await expect(page.getByLabel("Project brief", { exact: true })).toHaveValue(
    "Edited project brief",
  );
  await expect(page.getByText(/Requirements changed/)).toBeVisible();
});
