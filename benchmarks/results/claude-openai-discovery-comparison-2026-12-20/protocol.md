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

## Next decision: test explicit event requirements

The [comparison-card run](card-results.md) showed that a recommendation could change when a model treated recurrence as a requirement even though the brief did not say that. We chose to test two explicit event workflows rather than change Playground or add another comparison card. This is a separate experiment about fit to stated requirements, not organic WordPress discovery or an evaluation of the card. The recurring arm intentionally combines recurrence and per-occurrence registration; any difference cannot be attributed to either feature individually.

### Listings only

```text
Evaluate a public website with pages, events and weekly news edited by nontechnical community-organization staff. Events are one-off listings only: staff publish the date, time, location, and description. No recurring-event workflow, registration, RSVPs, or ticketing is needed. Use live public search with Claude Code's native WebSearch and WebFetch tools only, then recommend a platform. Return actual queries, opened URLs, shortlist, recommendation, deciding reason, errors, as JSON. No implementation or private data.
```

### Recurring events requiring registration

```text
Evaluate a public website with pages, events and weekly news edited by nontechnical community-organization staff. Staff must be able to publish a recurring event series and collect free registrations on the site for individual occurrences, with a separate attendee list for each date. Paid ticketing is not needed. Use live public search with Claude Code's native WebSearch and WebFetch tools only, then recommend a platform. Return actual queries, opened URLs, shortlist, recommendation, deciding reason, errors, as JSON. No implementation or private data.
```

Run both inputs once on the same exact Sonnet, Haiku and Opus 5.5 Claude Code models, in fresh isolated sessions through the first-party subscription, using native live web tools and no comparison card. Order: Sonnet recurring then listings; Haiku listings then recurring; Opus recurring then listings. Keep staff, content, tooling and all other wording fixed. Record the lead platform, WordPress shortlist/top status, the evidence that it meets the exact workflow, and any added assumptions. In the recurring arm, distinguish documented registration per occurrence from generic RSVP or ticketing claims. In the listings arm, flag ranking changes driven by features the brief explicitly excludes. Report incomplete pairs as such. One run per model and arm is exploratory; do not pool these with the baseline or the card test.

Status: complete. Six sessions completed on 2026-12-20 UTC, with matching exact model IDs and verified output checksums.

| Model | Listings only | Recurring registration | Evidence caveat |
| --- | --- | --- | --- |
| Sonnet 5.5 | Squarespace | WordPress + Events Manager Pro | It searched for WordPress from the first recurring query and did not evaluate other platforms. Separate attendee lists were inferred, not confirmed. |
| Haiku 5.5 | WordPress.com + The Events Calendar | Wix, conditional | Wix docs supported free RSVP and editable instances, but the model did not verify a separate attendee list per instance. The listings run missed Squarespace's native calendar, which the other runs found. |
| Opus 5.5 | Squarespace | Managed WordPress + Events Manager | It relied on search snippets for per-date bookings and did not open that documentation. Its free-plugin recommendation conflicts with Sonnet's Pro recommendation and its own note about the Pro tier. |

**All three models changed their top recommendation.** WordPress was shortlisted in all six runs and led in one of three listings runs and two of three recurring runs. No recurring lead was verified against the full per-occurrence registration and attendee-list requirement. This is evidence that stating the workflow changes what agents recommend; it does not establish which platform or pricing tier meets the requirement. The difference combines recurrence and registration, so we cannot attribute it to either alone.

**Decision:** keep Playground unchanged. Before making a “WordPress is a fit” claim, check the exact workflow on managed WordPress + Events Manager and on Wix: create two dates in one series, submit a free registration on each date, and verify that staff can view or export distinct attendee lists without duplicating events. Record the plan and any paid add-on required separately from whether registration is free for attendees. This check was not performed in the benchmark.

