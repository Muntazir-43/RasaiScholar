# Phase 1.1 — Complete UI/UX Redesign and Design System Refinement

> Archive note. The original screenshots are kept locally under `docs/phases/screenshots/phase-1-1/`. The table records the historical coverage. See the [release walkthrough](../demo/README.md) and [published screenshots](phase-7.md#visual-inspection) for shareable evidence.

> Historical report. Screenshot links in this report refer to the owner’s local capture archive. See [Phase 1.2](phase-1-2.md) for the published comparisons.

**Status — PASS for Phase 1.1 verification** · Visual approval pending

## 1. Reference study and baseline

Both live references were inspected in Playwright at 1440 px and 375 px before the redesign. ScholarReach illustrated the overall workflow with its product preview. Prof Insider made the first action concrete and kept subsequent onboarding choices short. The earlier RasaiScholar UI had a text-heavy landing hero, thin account pages, and a workspace that explained planned features without a practice flow. [Reference comparison and internal capture details](phase-1-1-references.md).

## 2. Implemented design

- Rebuilt the landing page around an interactive evidence preview, a four-part journey, and three country-specific images. The preview demonstrates profile confirmation, research evidence, and a draft reviewed in Gmail.
- Rebuilt sign-in and registration as responsive account previews with disabled fields and a keyboard-operable validation example. There is no form submission or credential collection.
- Rebuilt Overview, desktop and mobile navigation, and the six linked workspace previews. The sample journey supports CV review, preference checks, evidence inspection, selection, and draft review.
- Added token-based light and dark themes, a persistent browser preference, matching bilingual logos, and reusable controls, evidence rows, status, loading and empty-state patterns.

[Refined design system](../ui-design-system.md) · [Updated traceability](../requirements-traceability.md) · [Phase status](../phase-status.md).

## 3. Files and decisions

| Area | Files |
|---|---|
| Theme and tokens | [Root layout](../../apps/web/app/layout.tsx), [tokens and styles](../../apps/web/app/globals.css), [theme control](../../apps/web/components/theme-switch.tsx) |
| Public and account | [Landing](../../apps/web/app/(public)/page.tsx), [public layout](../../apps/web/app/(public)/layout.tsx), [public navigation](../../apps/web/components/public-navigation.tsx), [account preview](../../apps/web/components/account-availability.tsx) |
| Workspace | [Overview](../../apps/web/app/(workspace)/overview/page.tsx), [preview route](../../apps/web/app/(workspace)/%5Bsection%5D/page.tsx), [shell](../../apps/web/components/app-shell.tsx), [workspace header](../../apps/web/components/workspace-page.tsx), [preview interactions](../../apps/web/components/workspace-previews.tsx) |
| Reusable UI | [Workflow demo](../../apps/web/components/workflow-demo.tsx), [evidence and states](../../apps/web/components/preview-patterns.tsx), [brand](../../apps/web/components/brand.tsx), [button](../../apps/web/components/ui/button.tsx), [sheet](../../apps/web/components/ui/sheet.tsx) |
| Images and QA | [China](../../apps/web/public/destinations/china.webp), [South Korea](../../apps/web/public/destinations/korea.webp), [Japan](../../apps/web/public/destinations/japan.webp), [unit tests](../../apps/web/tests/unit/navigation.test.ts), [browser matrix](../../apps/web/tests/e2e/foundation.spec.ts) |

The existing Next.js, React, TypeScript, Tailwind and Radix-based shadcn setup is used. The browser stores only the theme choice. Preview inputs and selected states live in React state or unsubmitted controls. Backend, database schema, and dependency lockfiles are outside the changes.

## Before and after

The local comparison gallery is in `review.html`. The package contains 16 baseline and 89 redesigned captures across pages and interaction states. The gallery's controls and image loading were checked in Chrome. The original design had a single light theme.

| Page | Original light | Redesigned light | Redesigned dark |
|---|---|---|---|
| Landing | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Get started | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Sign in | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Overview | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Discover | Introduced in Phase 1.1 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Runs | Introduced in Phase 1.1 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Shortlist | Introduced in Phase 1.1 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Drafts | Introduced in Phase 1.1 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Profile | Introduced in Phase 1.1 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |
| Settings | Introduced in Phase 1.1 | 375 · 768 · 1280 · 1440 | 375 · 768 · 1280 · 1440 |

Additional states are available for the mobile site menu, dark workspace menu, CV review, loading and source error.

## 5. Verification

| Check | Result and scope |
|---|---|
| Frontend lint, TypeScript, unit tests and production build | Pass. Two unit tests and ten application routes in the production build |
| Playwright and axe | 18 tests covering four viewport widths and both themes. Checks include image loading, overflow, keyboard skip link, tab keys, menu dismissal and focus restoration, preview journeys, non-submitting account fields, and theme persistence. No tagged axe violations in the checked states |
| Visual inspection | Reviewed all page families on desktop and mobile and both themes. Adjusted the mobile CTA, shortened the account panel heading, and added keyboard focus when the sample CV step changes. Recaptured the first view with its default focus state |
| Backend regression and migration | 18 pytest checks passed on a disposable PostgreSQL 18.7 instance. The clean migration succeeded and the repeat applied zero migrations. Existing Starlette/httpx deprecation warning remains |
| Reference review | Public landing layouts and entry screens sampled at two viewport widths. No registration, sign-in or post-authenticated flows were executed |

## 6. Skills, cost and limits

Frontend and UI/UX skills guided the design, and the testing skill guided the matrix and focus checks. Playwright MCP inspected the live references. The local Playwright runner and axe verified the app. Context7 supplied Next.js pre-paint theme and responsive image guidance. shadcn MCP confirmed the underlying Radix conventions. The built-in image-generation skill created three fictional destination scenes. [Tool inventory](../tool-inventory.md) · [Image prompts](phase-1-1-references.md#exact-image-prompts).

Additional software spend was **$0**. There were **zero n8n workflow executions**. Authentication, actual CV upload, academic-source retrieval, and Gmail connection remain assigned to later phases. Accessibility verification covers the tested states and does not establish formal conformance.

## 7. Suggested commit

`feat(web): redesign RasaiScholar landing, themes and workspace previews`

Await visual approval before Phase 2.
