# Phase 1.1 — Complete UI/UX Redesign and Design System Refinement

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

Open the [interactive comparison gallery](screenshots/phase-1-1/review.html) or select a full-size capture below. The package contains 16 baseline and 89 redesigned captures across pages and interaction states. The gallery's controls and image loading were checked in Chrome. The original design had a single light theme.

| Page | Original light | Redesigned light | Redesigned dark |
|---|---|---|---|
| Landing | [375](screenshots/phase-1-1/before/landing-375.png) · [768](screenshots/phase-1-1/before/landing-768.png) · [1280](screenshots/phase-1-1/before/landing-1280.png) · [1440](screenshots/phase-1-1/before/landing-1440.png) | [375](screenshots/phase-1-1/after/landing-375-light.png) · [768](screenshots/phase-1-1/after/landing-768-light.png) · [1280](screenshots/phase-1-1/after/landing-1280-light.png) · [1440](screenshots/phase-1-1/after/landing-1440-light.png) | [375](screenshots/phase-1-1/after/landing-375-dark.png) · [768](screenshots/phase-1-1/after/landing-768-dark.png) · [1280](screenshots/phase-1-1/after/landing-1280-dark.png) · [1440](screenshots/phase-1-1/after/landing-1440-dark.png) |
| Get started | [375](screenshots/phase-1-1/before/get-started-375.png) · [768](screenshots/phase-1-1/before/get-started-768.png) · [1280](screenshots/phase-1-1/before/get-started-1280.png) · [1440](screenshots/phase-1-1/before/get-started-1440.png) | [375](screenshots/phase-1-1/after/get-started-375-light.png) · [768](screenshots/phase-1-1/after/get-started-768-light.png) · [1280](screenshots/phase-1-1/after/get-started-1280-light.png) · [1440](screenshots/phase-1-1/after/get-started-1440-light.png) | [375](screenshots/phase-1-1/after/get-started-375-dark.png) · [768](screenshots/phase-1-1/after/get-started-768-dark.png) · [1280](screenshots/phase-1-1/after/get-started-1280-dark.png) · [1440](screenshots/phase-1-1/after/get-started-1440-dark.png) |
| Sign in | [375](screenshots/phase-1-1/before/sign-in-375.png) · [768](screenshots/phase-1-1/before/sign-in-768.png) · [1280](screenshots/phase-1-1/before/sign-in-1280.png) · [1440](screenshots/phase-1-1/before/sign-in-1440.png) | [375](screenshots/phase-1-1/after/sign-in-375-light.png) · [768](screenshots/phase-1-1/after/sign-in-768-light.png) · [1280](screenshots/phase-1-1/after/sign-in-1280-light.png) · [1440](screenshots/phase-1-1/after/sign-in-1440-light.png) | [375](screenshots/phase-1-1/after/sign-in-375-dark.png) · [768](screenshots/phase-1-1/after/sign-in-768-dark.png) · [1280](screenshots/phase-1-1/after/sign-in-1280-dark.png) · [1440](screenshots/phase-1-1/after/sign-in-1440-dark.png) |
| Overview | [375](screenshots/phase-1-1/before/overview-375.png) · [768](screenshots/phase-1-1/before/overview-768.png) · [1280](screenshots/phase-1-1/before/overview-1280.png) · [1440](screenshots/phase-1-1/before/overview-1440.png) | [375](screenshots/phase-1-1/after/overview-375-light.png) · [768](screenshots/phase-1-1/after/overview-768-light.png) · [1280](screenshots/phase-1-1/after/overview-1280-light.png) · [1440](screenshots/phase-1-1/after/overview-1440-light.png) | [375](screenshots/phase-1-1/after/overview-375-dark.png) · [768](screenshots/phase-1-1/after/overview-768-dark.png) · [1280](screenshots/phase-1-1/after/overview-1280-dark.png) · [1440](screenshots/phase-1-1/after/overview-1440-dark.png) |
| Discover | Introduced in Phase 1.1 | [375](screenshots/phase-1-1/after/discover-375-light.png) · [768](screenshots/phase-1-1/after/discover-768-light.png) · [1280](screenshots/phase-1-1/after/discover-1280-light.png) · [1440](screenshots/phase-1-1/after/discover-1440-light.png) | [375](screenshots/phase-1-1/after/discover-375-dark.png) · [768](screenshots/phase-1-1/after/discover-768-dark.png) · [1280](screenshots/phase-1-1/after/discover-1280-dark.png) · [1440](screenshots/phase-1-1/after/discover-1440-dark.png) |
| Runs | Introduced in Phase 1.1 | [375](screenshots/phase-1-1/after/runs-375-light.png) · [768](screenshots/phase-1-1/after/runs-768-light.png) · [1280](screenshots/phase-1-1/after/runs-1280-light.png) · [1440](screenshots/phase-1-1/after/runs-1440-light.png) | [375](screenshots/phase-1-1/after/runs-375-dark.png) · [768](screenshots/phase-1-1/after/runs-768-dark.png) · [1280](screenshots/phase-1-1/after/runs-1280-dark.png) · [1440](screenshots/phase-1-1/after/runs-1440-dark.png) |
| Shortlist | Introduced in Phase 1.1 | [375](screenshots/phase-1-1/after/shortlist-375-light.png) · [768](screenshots/phase-1-1/after/shortlist-768-light.png) · [1280](screenshots/phase-1-1/after/shortlist-1280-light.png) · [1440](screenshots/phase-1-1/after/shortlist-1440-light.png) | [375](screenshots/phase-1-1/after/shortlist-375-dark.png) · [768](screenshots/phase-1-1/after/shortlist-768-dark.png) · [1280](screenshots/phase-1-1/after/shortlist-1280-dark.png) · [1440](screenshots/phase-1-1/after/shortlist-1440-dark.png) |
| Drafts | Introduced in Phase 1.1 | [375](screenshots/phase-1-1/after/drafts-375-light.png) · [768](screenshots/phase-1-1/after/drafts-768-light.png) · [1280](screenshots/phase-1-1/after/drafts-1280-light.png) · [1440](screenshots/phase-1-1/after/drafts-1440-light.png) | [375](screenshots/phase-1-1/after/drafts-375-dark.png) · [768](screenshots/phase-1-1/after/drafts-768-dark.png) · [1280](screenshots/phase-1-1/after/drafts-1280-dark.png) · [1440](screenshots/phase-1-1/after/drafts-1440-dark.png) |
| Profile | Introduced in Phase 1.1 | [375](screenshots/phase-1-1/after/profile-375-light.png) · [768](screenshots/phase-1-1/after/profile-768-light.png) · [1280](screenshots/phase-1-1/after/profile-1280-light.png) · [1440](screenshots/phase-1-1/after/profile-1440-light.png) | [375](screenshots/phase-1-1/after/profile-375-dark.png) · [768](screenshots/phase-1-1/after/profile-768-dark.png) · [1280](screenshots/phase-1-1/after/profile-1280-dark.png) · [1440](screenshots/phase-1-1/after/profile-1440-dark.png) |
| Settings | Introduced in Phase 1.1 | [375](screenshots/phase-1-1/after/settings-375-light.png) · [768](screenshots/phase-1-1/after/settings-768-light.png) · [1280](screenshots/phase-1-1/after/settings-1280-light.png) · [1440](screenshots/phase-1-1/after/settings-1440-light.png) | [375](screenshots/phase-1-1/after/settings-375-dark.png) · [768](screenshots/phase-1-1/after/settings-768-dark.png) · [1280](screenshots/phase-1-1/after/settings-1280-dark.png) · [1440](screenshots/phase-1-1/after/settings-1440-dark.png) |

Additional states are available for the [mobile site menu](screenshots/phase-1-1/after/site-menu-375-light.png), [dark workspace menu](screenshots/phase-1-1/after/workspace-menu-375-dark.png), [CV review](screenshots/phase-1-1/after/profile-review-1280-light.png), [loading](screenshots/phase-1-1/after/runs-loading-1280-light.png) and [source error](screenshots/phase-1-1/after/runs-error-1280-light.png).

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
