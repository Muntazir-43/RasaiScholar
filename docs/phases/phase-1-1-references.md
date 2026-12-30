# Phase 1.1 reference study

Reviewed the two public sites with Playwright at 1440 and 375 px. Captured landing and entry views for internal review under the ignored `.playwright-mcp` directory. Observations are from public screens. No accounts were created and no personal information was entered.

| Topic | ScholarReach AI | Prof Insider | Application to RasaiScholar |
|---|---|---|---|
| Identity and typography | Dark purple and blue, Inter, large centered headline with typographic emphasis, high-energy accents | Bright neutral foundation with green actions, Plus Jakarta Sans and shorter headline blocks | Geist typography, evergreen and mint, left-aligned outcome and a consistent action color |
| Navigation and conversion | Desktop anchors for workflow, features, pricing and FAQs. Compact Get Started, theme button and menu on mobile | Minimal desktop and mobile header with sign-in and Get Started. Homepage promotes seeing an example email | Retain three high-value public links, a persistent theme choice and explicit account and workspace options |
| Product demonstration | Illustrative professor list and email approval near the hero, then a staged CV-to-outreach explanation | Desktop shows a compact workflow tableau. Mobile presents a recognizable email compose view. Feature sections show profiling and message editing | Use an original keyboard-operable profile, research and draft preview. Keep evidence categories visible, with fixed synthetic data |
| Section rhythm | Centered hero followed by longer feature, university, testimonial, pricing and FAQ sections | Short CTA near the hero, followed by demos, steps, social proof and FAQ | Keep destinations, workflow, final CTA and footer. Let students enter the workspace from the workflow section |
| Component and interaction patterns | Status chips, theme switch, mobile menu, FAQ disclosure and multiple animated transitions | Clear green buttons, compact controls, motion in product examples and onboarding choices | Use restrained feedback, a focus-managed drawer and labeled tabs. Avoid autoplay and simulated live counts |
| Responsive behavior | Both widths rendered without horizontal document overflow. Mobile stacks the copy and demo and exposes a named menu | Both widths rendered without horizontal document overflow. Mobile puts the action and compose example in a single column | Put the main action before the demo on smaller screens and make the preview independently usable with keyboard and touch |
| Entry screens and accessibility | Registration rendered a single account form with identity, contact and password fields after hydration. The named mobile menu opened. Escape closure remained unconfirmed in the sampled interaction | Onboarding rendered a single motivation question with option cards and a Continue action after a loading state. The sign-in shell was observed without entering credentials | Show account availability before the fields, demonstrate example validation, test keyboard focus and retain stable previews while loading |

The strongest ScholarReach principle was early explanation through an illustrative workflow. Prof Insider demonstrated the value of one obvious action and a concrete next step. RasaiScholar uses these principles with its own layout, evidence hierarchy and branding. Automated sending, paid plans, guarantees, testimonials and success numbers are outside this redesign.

ScholarReach initially returned a browser QUIC error. Playwright navigation through `www` reached the canonical host and captured both viewport layouts. Form submission, post-auth screens, network behavior after sign-in and formal accessibility conformance were outside the review. [ScholarReach AI](https://scholereachai.com/) · [Prof Insider](https://profinsider.com/)

## Phase 1 baseline

The original landing page repeated explanatory text and put a static review panel beside a large editorial headline. The account screens had a notice and links with substantial unused space. The workspace described future sections and did not let the reviewer try those patterns. Repeated unavailable-state text diluted navigation hierarchy. The evidence was visible only in light mode.

All four original pages were recaptured at the four review widths. See the [before-and-after index](phase-1-1.md#before-and-after).

## Destination assets

The built-in image generator made the three illustrative scenes. They depict fictional campuses. Workspace copies are optimized WebP files in [destinations](../../apps/web/public/destinations). The shared generation prompt asked for a wide 3:2 original editorial architectural photograph, natural daylight, balanced composition, no recognizable campus and no text, signage, logos or watermark.

- `china.webp` depicts a fictional eastern China research campus with a pavilion, stone bridge, lake and willow trees.
- `korea.webp` depicts a fictional Seoul campus with a sand-colored library, forested mountain and autumn gingko trees.
- `japan.webp` depicts a fictional Kyoto campus with a brick arcade and cherry trees.

Route copy gives examples and defers eligibility and availability to official calls. [China Scholarship Council application guide](https://campuschina.org/Upload/file/20240408/20240408111909_5912.pdf) · [Study in Korea scholarships](https://www.studyinkorea.go.kr/graduate/plan/scholarship.do?tab=etc-tab1) · [MEXT scholarship routes](https://www.studyinjapan.go.jp/en/planning/scholarships/mext-scholarships/).

## Exact image prompts

The built-in tool received one prompt per scene.

- **china.webp** Wide 3:2 original editorial architectural photograph for RasaiScholar's academic destinations section. Fictional eastern China research university, classical Chinese pavilion and stone bridge beside a lake, contemporary university library partly visible behind willow trees, spring foliage, pale morning sky. Natural documentary photography, balanced daylight, medium contrast, clean composition with important subject in the central 70%, believable materials. This is illustrative and must not reproduce any recognizable real campus. No people close to camera, no text, no signage, no logos, no watermarks, no split panels, no design overlays.

- **korea.webp** Wide 3:2 original editorial architectural photograph for RasaiScholar's academic destinations section. Fictional South Korean university campus in Seoul, modern sand-colored university library at the foot of a forested mountain, autumn gingko trees and stone pedestrian steps. Natural documentary photography, balanced daylight, medium contrast, clean composition with important subject in the central 70%, believable materials. This is illustrative and must not reproduce any recognizable real campus. No people close to camera, no text, no signage, no logos, no watermarks, no split panels, no design overlays.

- **japan.webp** Wide 3:2 original editorial architectural photograph for RasaiScholar's academic destinations section. Fictional Japanese university campus in Kyoto, warm brick academic building with covered arcade and a pedestrian path, flowering cherry trees, subtle mountains in the far background. Natural documentary photography, balanced daylight, medium contrast, clean composition with important subject in the central 70%, believable materials. This is illustrative and must not reproduce any recognizable real campus. No people close to camera, no text, no signage, no logos, no watermarks, no split panels, no design overlays.
