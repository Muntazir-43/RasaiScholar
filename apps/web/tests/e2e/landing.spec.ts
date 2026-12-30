import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (const width of [375, 768, 1280, 1440]) {
  for (const theme of ["light", "dark"] as const) {
    test.describe(`Tour at ${width}px in ${theme}`, () => {
      test.use({ viewport: { width, height: width === 375 ? 812 : 960 }, colorScheme: theme,
        reducedMotion: "no-preference", hasTouch: width < 1000 });
      test("motion, navigation and illustrative steps", async ({ page }) => {
        test.setTimeout(90_000);
        const errors: string[] = [];
        page.on("console", message => {
          if (message.type() === "error" || /hydration/i.test(message.text())) errors.push(message.text());
        });
        page.on("pageerror", error => errors.push(error.message));
        await page.goto("/");
        await expect(page.locator(".landscape")).toHaveCSS("animation-name", "settle");
        await expect.poll(() => page.evaluate(() => performance.getEntriesByType("resource")
          .filter(r => r.name.includes("lake-")).map(r => r.name.split("/").pop())))
          .toEqual([`lake-${theme === "dark" ? "night" : "day"}-${width < 720 ? 960 : 2172}.webp`]);

        if (width < 920) {
          await page.getByLabel("Open site menu").tap();
          await page.getByRole("dialog").getByText("How it works").tap();
          await expect(page.getByRole("dialog")).toBeHidden();
        } else {
          await page.getByRole("navigation", { name: "Main navigation" }).getByText("How it works").click();
        }
        await expect(page).toHaveURL(/#how-it-works$/);
        const tour = page.locator("#how-it-works");
        await expect(tour).toBeInViewport();
        await expect(tour.getByText("Illustrative data", { exact: false })).toBeVisible();
        await expect(tour.getByLabel("Previous step")).toBeDisabled();
        const next = tour.getByRole("button", { name: "Next step" });
        const height = await tour.locator(".tour-panel").evaluate(node => node.clientHeight);
        for (let step = 1; step <= 7; step++) {
          await expect(tour.locator('[aria-current="step"]')).toHaveAccessibleName(new RegExp("^Step " + step));
          expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
          expect(await tour.locator(".tour-panel").evaluate(node => node.clientHeight)).toBe(height);
          if (step < 7) await next.click();
        }
        await expect(tour.getByText(/Nothing sent/)).toBeVisible();
        await tour.getByRole("button", { name: "Restart tour" }).click();
        await tour.getByRole("button", { name: /Step 4/ }).press("Enter");
        await expect(tour.getByText(/Student funding · Unconfirmed/)).toBeVisible();
        await tour.getByRole("button", { name: "Previous step" }).click();
        await expect(tour.getByText(/Find potential supervisors/)).toBeVisible();
        await page.emulateMedia({ reducedMotion: "reduce" });
        await expect(page.locator(".landscape")).toHaveCSS("animation-name", "none");
        await expect(page.locator("html")).toHaveCSS("scroll-behavior", "auto");
        await page.reload();
        await page.getByRole("tab", { name: /^Draft/ }).click();
        await expect(page.getByText("Example email")).toBeVisible();
        const audit = await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
        expect(audit.violations.map(v => [v.id, v.nodes.map(n => n.target)])).toEqual([]);
        await page.getByRole("link", { name: "Preview the workspace" }).click();
        await expect(page).toHaveURL(/\/overview$/);
        expect(errors).toEqual([]);
      });
    });
  }
}
