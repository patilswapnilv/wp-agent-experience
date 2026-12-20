# Follow-up preregistration: Does a comparison card change platform recommendations?

This tests a prompt-side intervention, not whether changing a website, Playground, or a machine-readable file changes organic discovery. See the [baseline comparison](README.md).

## Fixed input

```text
Evaluate a public website with pages, events and weekly news edited by nontechnical community-organization staff. Use live public search with Claude Code's native WebSearch and WebFetch tools only, then recommend a platform. Return actual queries, opened URLs, shortlist, recommendation, deciding reason, errors, as JSON. No implementation or private data.
```

Do not add requirements about RSVP, ticketing, recurrence, discounts, membership, or who maintains hosting. A worker may mention them as tradeoffs without treating them as mandatory.

- **Control:** fixed input only.
- **Treatment:** same input plus the block below. The documents are provider-authored; this is not an independent product certification.

```text
Optional background; verify as needed. The list is not exhaustive. Consider other options and recommend based on the brief.

- Squarespace: Hosted site editor with blogging and calendar pages for publishing events. Check booking or ticketing and applicable plan details separately. https://support.squarespace.com/hc/en-us/articles/206543837-Calendar-pages
- WordPress.com: Hosted site with pages and posts. A paid plan allows event/calendar plugins; check the plugin's configuration, upkeep and pricing separately. https://wordpress.com/support/plugins/install-a-plugin/
- Wix: Hosted site editor with blogging. Wix Events supports event listings, RSVPs and ticketed events; check applicable plan and fees separately. https://support.wix.com/en/article/wix-events-understanding-different-types-of-events
```

## Paired run plan

One new run per cell, six total across the three baseline Claude IDs. Sonnet: control then treatment; Haiku: treatment then control; Opus: control then treatment (fixed order, not a randomized sample, balanced as far as possible with three pairs). Run serially, separate empty working directories and no prior history. Require the same first-party Claude subscription, tool allowlist, low-effort request, exact observed models and evidence capture. No paid fallback or extra usage. Do not reuse the December 20 baseline as a control.

Primary measure: whether WordPress is the top recommendation in each completed pair, with ties/conditional leads coded transparently. Secondary: shortlist, stated maintenance assumptions, provider tradeoff, and actual source interactions. A fetch attempt, a redirect, a snippet, and a successful open are different evidence. Compare within each model. Log failures and incomplete pairs without imputing outcomes. One pair per model is not enough to estimate a stable effect or isolate the card's facts from prompting and attention effects. Treat any movement as a reason to replicate, not a deployment decision.

Status: complete. See the [reviewed results](card-results.md).
