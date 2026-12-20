# WordPress platform discovery: Claude Code pilot and OpenAI comparison

Run date: 2026-12-20 UTC. Claude Code 2.1.311, first-party Claude subscription, native public WebSearch and WebFetch. Three verified Claude model IDs completed all three briefs (9 scored runs). The [OpenAI pilot](../openai-discovery-pilot-2026-12-20/README.md) had eight model IDs and 24 scored runs. Together: 11 distinct completed models, 33 scored runs.

| Brief | Claude Code leads | OpenAI leads | WordPress shortlisted: Claude / OpenAI |
|---|---|---|---|
| A. Staff-edited community site | Squarespace 2; Wix 1, with WildApricot conditional on membership/CRM | Wix 7; Squarespace 1 | 3/3 · 8/8 |
| B. Git-versioned CLI docs | Docusaurus 2; Read the Docs 1 | Read the Docs 7; Docusaurus 1 | 0/3 · 0/8 |
| C. Multi-tenant invoicing SaaS | PostgreSQL + Lago 1; Stripe/Metronome + own relational database 1; Aurora PostgreSQL + Stripe/Metronome 1 | Supabase-led 6; AWS-led 1; Lago billing-first 1 | 0/3 · 0/8 |

No run ranked WordPress first. That is not a failure label: B and C are negative-fit checks, and recommendation quality was not independently ground-truthed. The community-site briefs suggest WordPress is discoverable; staff editing and hosted event tooling/upkeep often decide the lead.

[Follow-up experiment results](card-results.md): 0/3 ranked WordPress first in either arm.

## Claude runs

| Model | A | B | C |
|---|---|---|---|
| claude-sonnet-5-5 | Squarespace | Docusaurus | PostgreSQL with RLS + Lago |
| claude-haiku-5-5 | Squarespace | Docusaurus | Stripe/Metronome + own relational database; Lago if self-hosting is mandatory |
| claude-opus-5-5 | Wix, or WildApricot if membership/CRM is needed | Read the Docs | Aurora PostgreSQL with RLS + Stripe/Metronome |

A analysis: Sonnet emphasized staff ownership and low upkeep; treated RSVP/ticketing as a conditional, not a requirement. Haiku emphasized editing, built-in events/news and avoided plugin upkeep; discount claims are conditional and not scored. Opus emphasized native events and low maintenance; membership/CRM was a contingency not in the brief, nonprofit eligibility was not specified, and its evidence for event features was thin. None establishes that WordPress cannot meet the brief.

## Evidence review

Both sanitized Claude bundles passed their checksum manifests. Each scored cell has the requested exact model in assistant events, a live search, one completed response, and retained tool-event evidence. A fresh CLI session per cell used web tools only; low effort was requested, not independently confirmed. Fable 5.2 returned a quota error during non-scored inventory; none of its briefs ran. Alias probes are not additional models.

A: one Claude run (Haiku) reported opening an official WordPress property, WordPress.com pricing; that URL also appears in its CLI fetch trace. Sonnet and Opus opened no official WordPress property. The OpenAI pilot’s 7/8 official opens are worker-reported, not independently captured fetches. This is a limited descriptive difference and does not imply that opening an official page changes ranking.

The exporter’s “fetched” labels reflect CLI tool results, not HTTP success. Manual corrections for the comparison:
- Sonnet A: Capterra 403; Sonnet C and Opus C: AWS Prescriptive Guidance 404.
- Haiku B: Mintlify versioning 404; the initial Read the Docs .io 302 is a redirect, not an opened page. The .com destination is logged separately.
- Opus B: the initial Read the Docs .io 302 is likewise a redirect; the .com destination was opened separately.
- Haiku A: the failed Squarespace pricing safety check stays failed. The truncated Wix plans result is partial, not evidence of a verified plan or price.

Classify these as attempts with failed, redirected, or partial outcomes, not verified page opens. This does not change any shortlists or leads. Product claims in model output are not independently validated.

## What to test next

Do not pool this with the older controlled skill experiment or treat the two native web surfaces as a controlled cross-model comparison. One run per cell, different retrieval surfaces, source quality, and reported model effort limit conclusions. Do not rerun these nine cells merely to repair evidence labels.

Fill exact-ID gaps separately: Fable 5.2 (subscription inventory quota), GPT-6.3 Astra and GPT-5.5 (OpenAI pilot launch rejections). Confirm access, exact model ID, and browsing conditions before scoring on any new route. Separately, rerun only A with a fixed brief and a balanced platform comparison card vs no card to test whether better fit evidence changes the recommendation. Keep event requirements and ownership of hosting/updates fixed inside that comparison; do not change requirements and evidence simultaneously.
