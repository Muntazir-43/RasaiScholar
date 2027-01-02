# What the MVP demonstrated

**Scope** · Controlled local portfolio evaluation. Synthetic applicants, permitted public academic data and registered testers. All provider observations below were collected by 1 January 2027. Phase 8 validated local reproducibility and compared the saved graphs read-only. It did not rerun external research, Gemini or Gmail.

[Protocol](evaluation.md#measurement-protocol) · [Original and repeat searches](phases/phase-7.md#live-synthetic-research) · [All 40 judgments](phases/phase-7-audit.md) · [Worksheet without scores](phases/phase-7-review.md) · [Release checks](phases/phase-8.md)

## Discovery quality

**The pooled sample reached the 75% relevance target exactly.** The held-out subset scored 22/30. The original results include unsupported matches. The audit used one assistant reviewer checking independent DOI, publisher and university sources separately from the scorer. There was no second human review, inter-rater agreement, or real-applicant user study. One different judgment would move the pooled result by 2.5 percentage points.

| Profile and objective | Supported / audited | Rate |
|---|---:|---:|
| Development · South Korea, machine learning | 8/10 | 80% |
| Previously unseen · Japan, computer vision | 8/10 | 80% |
| Previously unseen · China, software engineering | 4/10 | 40% |
| Previously unseen · South Korea, NLP | 10/10 | 100% |
| Previously unseen subtotal | 22/30 | 73.3% |
| Predeclared pooled sample | **30/40** | **75%** |

The audit required a defensible method connection to the confirmed profile. A title mentioning computer vision in a sponsorship study was insufficient. Generic terms, correction notices and a publisher name conflict exposed limits in title-based scoring. Replaying the original twenty JP/KR ML rows moved an all-50 tie to scores of 50, 66 and 83 using corroboration, domain terms and experience. A wider spread does not prove better predictive quality. The original judgments stand. The weakest segment was software engineering in China.

## Verification reach versus precision

| Observation | Identity | Official contact |
|---|---:|---:|
| Initial live results, all cohorts | 7/60 | 2/60 |
| Previously unseen subset at first observation | 0/30 | 0/30 |
| Targeted W03 probes after reviewing three new sources | 3/3 | 2/3 |
| Same 30 leads in fresh end-to-end regression | 2/30 | 1/30 |
| Supported among distinct claims including targeted checks | 10/10 | 4/4 |

The initial 60 comprised seven verified faculty, 52 publication authors and one unavailable source. The allowlist grew from four to eleven exact source mappings. On repeat, one earlier Korean source was unavailable and the contact was withheld. The targeted checks were chosen after source research. They cannot be credited to the original unseen search. The point estimates among claims exceed the 95% target but the denominators are too small for a broad accuracy claim.

- **Publications.** 82 candidates screened and 60 leads displayed. 142 author/work occurrences covering 139 distinct DOIs. 110 occurrences had bounded abstract terms. 129 titles matched normalized Crossref fields, two needed the subtitle and eleven needed DataCite. Zero fabricated titles found. Five disputed author associations across two display names were quarantined. A correct title alone cannot establish authorship.
- **Funding.** All 60 initial funding states were unknown. No live positive grant or opening claim was available to grade. Positive funding precision is **unmeasured**. Synthetic tests exercise exact-source, date and intake checks. The six [curated routes](../supabase/seed/routes-v1.json) were supported at review, two per country. Dates can lapse. Consult the official call before relying on any route.

## Profile, outreach and mailbox safety

| Check | Evidence | What remains unknown |
|---|---|---|
| Local extraction | [Ten synthetic PDFs](../apps/api/tests/test_quality.py), initially 7/10 exact. After grade fixes 95/95 populated fields correct, 0/95 corrections, 15/15 missing or invalid fields blank | Accuracy on arbitrary layouts, scans, languages and unlabeled fields |
| Local composition | [Twelve fictional examples](../tests/fixtures/outreach-quality.json), six per degree goal. All 12 grounded one paper and the project and skill. Twelve distinct subjects, bodies and questions. 145–166 words. Zero final validation failures or retries | User preferences, recipient perception and reply rates |
| Diversity | Mean/max body trigram Jaccard across 66 pairs fell from 0.315/0.595 to 0.258/0.488 | Openings and closing structures still repeat. Overlap is descriptive, not an independent tone rating |
| Gemini | [One isolated Phase 6 request](phases/phase-6.md#5-exit-gate-and-cost), four synthetic planning suggestions, 87 input and 159 total tokens | No Gemini evaluation of the twelve drafts. No applicant or private correspondence was submitted |
| Gmail | One authorized self-addressed unsent draft in the intended tester account, 0/1 duplicate, 0/1 wrong mailbox. No corresponding activity in the second account. Both grants later disconnected and confirmed absent from Google connections | No professor-addressed write, send, public OAuth rollout or sustained mailbox load test |

The extra downloadable sample is a demonstration input outside the ten-case gold set. Its certification line illustrates the need for manual review. It does not change the evaluation.

## Completion, latency and spend

| Cohort | Complete | Explicit partial | Failed or cancelled | Median | Maximum |
|---|---:|---:|---:|---:|---:|
| Original six | 5/6 (83.3%) | 1/6 (16.7%) | 0/6 | 31.773 s | 38.725 s |
| Three repeat jobs | 1/3 (33.3%) | 2/3 (66.7%) | 0/3 | 36.594 s | 39.219 s |
| All nine admissions | 6/9 (66.7%) | 3/9 (33.3%) | 0/9 | 35.685 s | 39.219 s |

All nine reached a completed or explicitly partial terminal state within five minutes, exceeding the 90% combined threshold. Evidence gaps, disputed identity and an unavailable source account for the partial outcomes. There were zero provider retries in the nine jobs. Deliberate faults and cancellations are separate tests. This is a small single-worker sample, with no service-level guarantee.

The [Phase 7 ledger](n8n-runbook.md#phase-7-cloud-checkpoint) records 49 production attempts and three pinned checks, 136 OpenAlex calls and 1,360 credits. The owner's final readings were 927/1,000 n8n executions and 8,500/10,000 OpenAlex credits remaining. Phase 8 performed no workflow or provider executions. Additional mandatory software spend was **$0** on existing hardware and free allowances. No continuing free hosting is assumed.

## Next validation priorities

If a later study is approved, recruit an independent reviewer, freeze a fresh holdout before mapping more sources, report country-specific contact coverage and sample genuinely positive dated funding notices. Recheck the original 503 diagnostic if it recurs. Deployment, migration and further mailbox testing require separate decisions.
