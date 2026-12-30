import assert from "node:assert/strict";
import { test } from "node:test";
import { workspaceNavigation } from "../../lib/navigation.ts";
import { cn } from "../../lib/utils.ts";

test("workspace navigation preserves the PRD order and has unique routes", () => {
  assert.deepEqual(
    workspaceNavigation.map(({ label }) => label),
    ["Overview", "Discover", "Runs", "Shortlist", "Drafts", "Profile", "Settings"],
  );
  const routes = workspaceNavigation.map(({ href }) => href);
  assert.equal(new Set(routes).size, routes.length);
  assert.ok(routes.every(path => /^\/[a-z]+$/.test(path)));
});

test("component styles allow callers to override conflicting Tailwind classes", () => {
  assert.equal(cn("px-4 rounded-md", false, "px-2"), "rounded-md px-2");
});
