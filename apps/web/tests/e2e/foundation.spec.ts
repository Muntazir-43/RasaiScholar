import { register } from "./users";
import path from "node:path";
import { expect, test, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { workspaceNavigation } from "../../lib/navigation";

async function checkLayout(page: Page) {
  expect(await page.evaluate(() =>
    document.documentElement.scrollWidth <= document.documentElement.clientWidth,
  )).toBe(true);
  const { violations } = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  expect(violations.map(({ id, nodes }) => ({ id, targets: nodes.map(({ target }) => target) }))).toEqual([]);
}

async function capture(page: Page, filename: string, fullPage = true) {
  const directory = process.env.RASAISCHOLAR_SCREENSHOTS;
  if (!directory) return;
  await page.mouse.move(0, 0);
  await page.screenshot({ path: path.join(directory, filename), fullPage, animations: "disabled" });
}

for (const width of [375, 768, 1280, 1440]) {
  for (const theme of ["light", "dark"] as const) {
    test.describe(`${width}px ${theme}`, () => {
      test.use({
        viewport: { width, height: width === 375 ? 812 : 960 },
        colorScheme: theme,
        reducedMotion: "reduce",
      });
      const filename = (name: string) => `${name}-${width}-${theme}.png`;

      test("landing, working preview tabs, mobile menu and account availability", async ({ page }) => {
        test.setTimeout(100_000);
        const pageErrors: string[] = [];
        page.on("pageerror", error => pageErrors.push(error.message));
        page.on("console", message => { if (message.type() === "error") pageErrors.push(message.text()); });
        await page.goto("/");
        await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
        await expect(page.getByRole("heading", { level: 1 })).toHaveText("Find the right professor for your research.");
        for (const image of await page.getByRole("img", { name: /Illustrative campus scene/ }).all()) {
          await image.scrollIntoViewIfNeeded();
          await expect.poll(() => image.evaluate(node => (node as HTMLImageElement).naturalWidth), {timeout:15000}).toBeGreaterThan(0);
        }
        await page.evaluate(() => window.scrollTo(0, 0));
        await checkLayout(page);
        await capture(page, filename("landing"));
        await page.keyboard.press("Tab");
        await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
        await page.keyboard.press("Enter");
        await expect(page.getByRole("main")).toBeFocused();

        const profileTab = page.getByRole("tab", { name: /^Profile/ });
        await profileTab.click();
        await expect(profileTab).toHaveAttribute("aria-selected", "true");
        await expect(page.getByText("Sample academic profile")).toBeVisible();
        await page.keyboard.press("ArrowDown");
        await expect(page.getByRole("tab", { name: /^Research/ })).toHaveAttribute("aria-selected", "true");
        await page.getByRole("tab", { name: /^Draft/ }).click();
        await expect(page.getByText("Example email", { exact: true })).toBeVisible();

        if (width < 920) {
          const menu = page.getByRole("button", { name: "Open site menu" });
          await menu.focus();
          await page.keyboard.press("Enter");
          await expect(page.getByRole("dialog", { name: "Site navigation" })).toBeVisible();
          await checkLayout(page);
          await capture(page, filename("site-menu"), false);
          await page.keyboard.press("Escape");
          await expect(menu).toBeFocused();
        }

        await page.getByRole("main").getByRole("link", { name: "How it works" }).click();
        await expect(page).toHaveURL(/#how-it-works$/);
        await page.getByRole("main").getByRole("link", { name: "Get started" }).click();
        await expect(page).toHaveURL(/\/get-started$/);
        await expect(page.getByLabel("Email address")).toBeEditable();
        await expect(page.getByRole("button", { name: "Create account" })).toBeEnabled();
        await checkLayout(page);
        await capture(page, filename("get-started"));

        await page.getByRole("main").getByRole("link", { name: "Sign in" }).click();
        await expect(page.getByRole("heading", { name: "Sign in", exact: true })).toBeVisible();
        await expect(page.getByLabel("Password")).toBeEditable();
        await checkLayout(page);
        await capture(page, filename("sign-in"));
        await page.getByRole("main").getByRole("button", { name: "Sign in" }).click();
        await expect(page.getByLabel("Email address")).toBeFocused();
        expect(pageErrors).toEqual([]);
      });

      test("workspace navigation and all preview routes", async ({ page }) => {
        test.setTimeout(110_000);
        const errors: string[] = [];
        page.on("pageerror", error => errors.push(error.message));
        page.on("console", message => { if (message.type() === "error") errors.push(message.text()); });

        await register(page);
        await page.goto("/overview");
        await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
        const menu = page.getByRole("button", { name: "Open workspace menu" });
        if (width < 1024) {
          await menu.focus();
          await page.keyboard.press("Enter");
          const dialog = page.getByRole("dialog", { name: "Workspace navigation" });
          await expect(dialog).toBeVisible();
          await expect(dialog.getByRole("link", { name: "Profile" })).toBeVisible();
          await checkLayout(page);
          await capture(page, filename("workspace-menu"), false);
          await page.keyboard.press("Escape");
          await expect(dialog).toBeHidden();
          await expect(menu).toBeFocused();
          await menu.click();
          await dialog.getByRole("link", { name: "Runs" }).click();
          await expect(page).toHaveURL(/\/runs$/);
          await expect(dialog).toBeHidden();
        } else {
          const navigation = page.getByRole("navigation", { name: "Workspace" });
          await expect(menu).toBeHidden();
          await navigation.getByRole("link", { name: "Runs" }).click();
          await expect(navigation.getByRole("link", { name: "Runs" })).toHaveAttribute("aria-current", "page");
        }

        for (const { label, href } of workspaceNavigation) {
          await page.goto(href);
          await expect(page.getByRole("heading", { name: label, exact: true, level: 1 })).toBeVisible();
          await expect(page.getByText(["Profile","Overview","Settings","Drafts"].includes(label)?"Private workspace":["Discover","Runs","Shortlist"].includes(label)?"Research workspace":"Preview · sample data only")).toBeVisible();
          if (label==="Profile") await expect(page.getByText("Enter manually")).toBeVisible();
          await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
          await checkLayout(page);
          await capture(page, filename(href.slice(1)));
        }
        expect(errors).toEqual([]);
      });
    });
  }
}

test("sample onboarding, selection and draft workflow leaves accounts disconnected", async ({ page }) => {
  await page.goto("/preview");
  await page.getByRole("button", { name: "Load sample CV" }).click();
  await expect(page.getByRole("heading", { name: "Review sample details" })).toBeFocused();
  await capture(page, "profile-review-1280-light.png");
  await page.getByLabel("Research interest", { exact: true }).fill("Example research topic");
  await page.getByRole("button", { name: "Confirm sample profile" }).click();
  await expect(page.getByRole("heading", { name: "Sample review complete" })).toBeFocused();
  await register(page);
  await page.goto("/discover?sample=1");
  await page.getByLabel("Country").selectOption("Japan");
  await page.getByLabel("Degree").selectOption("PhD");
  await page.getByRole("button", { name: "Review preferences" }).click();
  await expect(page.getByText("PhD · Japan")).toBeVisible();
  await page.getByRole("link", { name: "View sample shortlist" }).click();
  await page.getByRole("checkbox", { name: "Select for practice" }).check();
  await page.getByRole("link", { name: "Open draft example" }).click();
  await expect(page).toHaveURL(/\/drafts\?sample=1$/);
  await expect(page.getByRole("button", { name: "Connect Gmail" })).toBeDisabled();
  await page.goto("/runs?sample=1");
  await page.getByRole("tab", { name: "Loading" }).click();
  await expect(page.getByRole("status")).toHaveText("Loading example");
  await capture(page, "runs-loading-1280-light.png");
  await page.getByRole("tab", { name: "Error" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Source temporarily unavailable" })).toBeVisible();
  await capture(page, "runs-error-1280-light.png");
  await page.getByRole("tab", { name: "Empty" }).click();
  await expect(page.getByText("No runs yet")).toBeVisible();
});

test("theme control persists across navigation and reload", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "light" });
  await page.goto("/");
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await register(page);
  await page.goto("/settings");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.getByRole("main").getByRole("button", { name: "Switch to light theme" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
});
