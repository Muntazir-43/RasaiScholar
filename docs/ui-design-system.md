# RasaiScholar design system

Phase 8 retained the approved interface. Release graphics and the [captioned walkthrough](demo/README.md) use the existing brand assets and typography. Evidence distinguishes synthetic fixtures, the earlier live results and the simulated review editor. See the [release checks](phases/phase-8.md).

## Phase 6 · Drafts

The protected Drafts workspace pairs the editor and its research source with mailbox and daily allowance panels. On narrow screens the panels stack. Changes reset approval. The controlled test identifies the connected mailbox as the sole destination. Show an explicit unchecked approval, separate create action, historical activity, pending cancellation, reconnect and uncertain-result guidance. The Gmail control is restricted to the matching connected version. The sample preview remains isolated from live activity.

## Phase 5 · Evidence and selection

The live shortlist keeps the existing responsive workspace, neutral cards, teal links and keyboard focus ring. Each lead shows a text identity badge, contact status, name and affiliation, fit or Unrated, topic and background explanation, a supporting publication link and separate opportunity labels. The header filters verified, eligible, selected, unverified and opportunity states. Sort by research fit, verified first or name. Checkboxes persist a set of at most five and remain disabled with an explanation on unsupported leads. Details expose source checks and publication dates. Scholarship disclosures distinguish the country checklist from the specific professor. The historical fixture presentation remains isolated.

## Phase 4 public source states

Discover distinguishes Local fixtures and OpenAlex · Live before submission. A live choice explains that selected country and research topics are public query inputs. Activity uses persisted W01/W02 stages, timestamps, reservations, usage and cache hits. The shortlist and history label the source. Details link to the OpenAlex author, institution, originating work and recent publications. The same view distinguishes indexed abstract availability from metadata. Keep role and contact warnings visible with outreach disabled. [Responsive evidence](phases/phase-4.md).

## Phase 3 signed-in research

Discover saves explicit preferences even before profile confirmation. It explains when the primary action is disabled. Topic buttons expose pressed state. Runs shows stored outcomes, purpose codes in readable text, elapsed time, usage and next actions. The client suspends polling in hidden tabs and backs off after errors. The shortlist keeps fit, evidence states and a link to the relevant run together. Details show score inputs, source and date, and why outreach is unavailable. All research screens label fictional content. The separate sample views are available via the sample query for design regression checks. See [rendered checks](phases/phase-3.md).

## Phase 2 account and profile patterns

Registration separates age and privacy consent with two unchecked controls. Protected screens show Private workspace. Research previews keep their sample label. Profile groups collapse to one column on narrow screens, with revision history below the editor. Missing and uncertain values have text labels. Editing invalidates review. Confirmation stays disabled until explicitly checked. Failed uploads retain manual entry. Settings separates sign-out from destructive actions and requires password plus typed confirmation. [Review captures](phases/phase-2.md).

Phase 1.1 establishes the public experience, account previews, and an interactive preview of the academic workflow. The English-first product preserves the supplied bilingual wordmarks and favicon. The next screen or decision should be visible from the current view.

## Visual system

Use Geist Sans for product and marketing typography. Headings use weight 600 with tight tracking. Body text uses 14–18 px and comfortable line heights. The public hero grows from about 42 px on a phone to 86 px at 1440. Page headings use 30–35 px, section headings 18–36 px, and secondary labels 12–14 px. Keep copy near its controls and cite evidence next to the specific claim.

| Semantic role | Light | Dark |
|---|---|---|
| Canvas | #FAFAFA | #09090B |
| Surface | #FFFFFF | #18181B |
| Text | #111827 | #FAFAFA |
| Secondary text | #536175 | #A9A9B3 |
| Primary action | #08786F | #4FD1C5 |
| Primary action text | #FFFFFF | #081817 |
| Link, focus and positive status | #08756D | #61D8CC |
| Highlight background | #F0F3F6 | #232327 |
| Divider | #E2E6EB | #303034 |
| Control outline | #798390 | #80808A |
| Error text | #A02E2C | #FFB3AD |
| Needs review text | #804F14 | #F3CD94 |

The landing page pairs Geist with locally served Instrument Serif italic. Daylight paper #FCF9F7 and moonlit charcoal #090A0E have separate ink landscapes. The account and overview panels use #17181F with #84E5D8 accents. Theme-sensitive UI inside these surfaces uses its own surface and text tokens. A 3 px focus ring with 3 px offset uses the active accent. Charcoal sections use mint for focus.

- Use a 4 px spacing base. Use 16–20 px mobile gutters, 24–32 px at tablet and 36–40 px desktop. The public container is capped at 1256 px and the workspace at 1280 px.
- Controls and links targeted for direct manipulation have 44 px minimum hit areas. Use 10 px radii for controls and 16 px for main surfaces. Use thin dividers and reserve stronger shadows for overlays and the hero demo.
- At 640 px, multi-column content can begin where reading widths permit. The public navigation expands at 920 px and the workspace sidebar begins at 1024 px. Keep semantic DOM order aligned with the visual flow.
- Local theme preference uses the operating-system setting initially and the explicit choice on later visits. The head script sets the theme before paint. All account and workspace sample values are transient.
- Use short color transitions. Reduce or remove motion when requested by the user. The loading example has a labeled status and uses reduced-motion-safe skeleton animation.

## Landing motion

Use CSS for the staggered entrance (55–175 ms offsets), a single 1.8 s landscape settle, 200–330 ms control feedback and the mobile drawer. Motion uses LazyMotion with domAnimation, a decelerating curve and 440–620 ms transitions for in-view content, panel swaps and the selected step connection. Keep the tour user-controlled. Respect reduced motion in both CSS and React, with no time-dependent access or continuous animation. Keep the landscape decorative and serve only the active theme and size. [Design evidence](phases/phase-1-2.md).

## Components

| Pattern | Intended use |
|---|---|
| Button and field | Primary actions, secondary links and explicit unavailable states. Inputs use labels and nearby feedback |
| Sheet | Mobile navigation with an accessible name, keyboard focus containment, dismissal and focus restoration |
| Tabs | Labeled workflow or state switches with keyboard navigation |
| Panel and status tag | Group a decision and describe its status with text. Avoid decorative status metrics |
| Evidence row | Put the source type beside the relevant claim. Show funding, recruitment, fit and contact independently |
| Empty state and example error | Explain the state and link to an action that is available |
| Workspace header and sidebar | Current page, theme and settings plus all seven PRD destinations. Preview mode stays visible |

## Journey and screen contracts

| Route | Phase 1.1 preview | Production behavior in its assigned phase |
|---|---|---|
| / | Seven-step illustrative walkthrough, vertical feature tabs, three illustrated destinations and workspace CTA | Marketing continues to describe the actual supported steps |
| /get-started, /sign-in | Disabled account fields, example validation and live preview navigation | Real registration, age and consent, authenticated sign-in and recovery |
| /overview | Sample onboarding entry, next steps and honest empty states | Next action, owned history and state-aware calls to action |
| /profile | Load built-in CV example, edit, confirm locally and reset | Validated upload, private parsing, correction and immutable confirmed revisions |
| /discover | Country, degree and topic selectors with local summary | Intake and funding preferences, eligibility checks, actual job admission |
| /runs | Sample, empty, loading and error previews | Show durable progress, elapsed time, tool outcomes, partial errors and safe cancellation |
| /shortlist | Fictional evidence record and selection demonstration | Filter and rank matches, review exact sources and only select verified eligible contacts |
| /drafts | Example text and visibly unavailable connection | Connect per-user Gmail, show validated draft state and manual send workflow |
| /settings | Working appearance preference and account availability | Profile, privacy, consent, Gmail disconnect and erasure |

After phase approval, each production screen must retain this evidence hierarchy and describe missing, stale or unavailable data explicitly. Recheck keyboard navigation, labels, focus restoration, contrast, image loading and overflow at 375, 768, 1280 and 1440 px in light and dark. See the [Phase 1.1 report](phases/phase-1-1.md), [integration contracts](integration-contracts.md) and [requirements traceability](requirements-traceability.md).

## Phase 7 shortlist

Lead, faculty and selectable counts make the gap between discovery and contact verification visible before filtering. Show topic and experience values, the cited paper and context attribution together. Keep funding, recruitment and eligibility separate. A filtered empty state offers a reset. An unavailable contact stays blocked with a reason. The responsive results and detail views retain the theme, typographic hierarchy, focus controls and reduced-motion behavior. [Browser evidence](phases/phase-7.md).
