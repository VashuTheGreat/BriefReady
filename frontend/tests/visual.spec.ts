import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
const pass = process.env.VISUAL_PASS || "final";
if (!/^[a-zA-Z0-9_-]+$/.test(pass))
  throw new Error("Invalid capture directory");
for (const width of pass === "before"
  ? [1440, 390]
  : [1440, 390, 320, 375, 768, 820, 1024, 1920]) {
  test("Document journey " + width, async ({ page }) => {
    test.setTimeout(60000);
    const dir = "tests/artifacts/" + pass + "/" + width + "/";
    const detailed = [390, 1440].includes(width);
    await page.setViewportSize({ width, height: width < 600 ? 844 : 960 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    async function capture(name: string) {
      await page.evaluate(() => document.fonts.ready);
      await page.evaluate(() => window.scrollTo(0, 0));
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
        name,
      ).toBeLessThanOrEqual(width);
      if (detailed || name === "review")
        await page.screenshot({ path: dir + name + ".png", fullPage: true });
      if (
        detailed &&
        [
          "home",
          "workspace",
          "review",
          "clarify",
          "brief",
          "evaluation",
        ].includes(name)
      ) {
        const report = await page.evaluate(
          async (code) => {
            const axe = window as unknown as {
              axe: {
                run: () => Promise<{
                  violations: { id: string; nodes: { target: string[] }[] }[];
                }>;
              };
            };
            if (!axe.axe) (0, eval)(code);
            const findings = await axe.axe.run();
            return {
              fcp: performance.getEntriesByName("first-contentful-paint")[0]
                ?.startTime,
              violations: findings.violations.map((v) => [
                v.id,
                v.nodes.length,
                v.nodes[0].target,
              ]),
            };
          },
          readFileSync("node_modules/axe-core/axe.min.js", "utf8"),
        );
        console.log(width, name, JSON.stringify(report));
        expect(report.violations).toEqual([]);
      }
    }
    await page.goto("/");
    await capture("home");
    await page.goto("/workspace");
    await capture("workspace");
    const submit = page.getByRole("button", { name: "Analyze request" });
    if (detailed) {
      await submit.click();
      await capture("empty");
      await page.getByLabel("Client message").fill("Design a poster.");
      let resume!: () => void;
      const waiting = new Promise<void>((r) => {
        resume = r;
      });
      await page.route(
        "**/api/v2/analyze",
        async (route) => {
          await waiting;
          await route.fulfill({ status: 503 });
        },
        { times: 1 },
      );
      await submit.click();
      await page.getByText("Cancel analysis").waitFor();
      await capture("loading");
      resume();
      await page.locator("form [role=alert]").waitFor();
      await capture("error");
    }
    await page.goto("/workspace?example=mobile");
    await submit.click();
    await page.locator("#review-heading").waitFor();
    await capture("review");
    await page.getByText("Resolve conflict").click();
    await capture("resolve");
    await page.keyboard.press("Escape");
    await page.getByRole("tab", { name: "Questions" }).click();
    await page.getByText("Enter client answer").first().click();
    await page
      .getByLabel("Answer 1", { exact: true })
      .fill("Deliver within 21 days.");
    await page.getByText("Analyze answer", { exact: true }).first().click();
    await page.getByText("Review decision").waitFor();
    await capture("clarify");
    await page.getByRole("tab", { name: "Brief" }).click();
    await page.getByText("Approve brief", { exact: true }).click();
    await capture("brief");
    if (detailed)
      await page.pdf({
        path: dir + "brief.pdf",
        format: "A4",
        printBackground: true,
      });
    await page.goto("/evaluation");
    await capture("evaluation");
  });
}

test("Semantic review distinguishes matched and challenge batches", async ({
  page,
}) => {
  await page.goto("/evaluation#semantic");
  const panel = page.locator("#semantic");
  await expect(panel.getByRole("heading", { name: "DeepEval" })).toBeVisible();
  await expect(panel.locator("tbody td")).toHaveCount(12);
  for (const width of [1440, 390, 320]) {
    await page.setViewportSize({ width, height: 900 });
    await page.evaluate(() => document.fonts.ready);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(width);
    await panel.screenshot({
      path: "tests/artifacts/" + pass + "/" + width + "/semantic.png",
    });
  }
  await panel.locator("summary").press("Enter");
  await expect(panel.locator(".semantic-details strong")).toHaveCount(12);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(320);
});
