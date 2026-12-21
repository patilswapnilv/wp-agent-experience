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

### Hands-on check: do the exports stay separate?

**Local WordPress: passed. Wix: supported by vendor documentation, not tested live.** The model results above are unchanged; this is a separate product verification.

#### WordPress + Events Manager

Tested on WordPress 7.2 with **free Events Manager 7.10.2**, PHP 8.5.7 and MySQL 9.6.0 in a fresh local install. No Pro add-on or paid checkout was used. Mail and outbound WordPress HTTP requests were disabled. The fixture used the plugin's event and booking APIs, not inserted booking rows or a custom CSV generator.

1. Enable repeating events. Create one synthetic series, February 1–2, 2027, 12:00–13:00 UTC, with a $0 ticket. The recurrence generator produced event IDs 5 and 6 from the same recurrence set (ID 2); the plugin generated distinct child tickets (IDs 3 and 4).
2. Save one approved booking using the plugin booking API per date: Fixture Alder on February 1 and Fixture Birch on February 2. The plugin recorded each booking at $0.
3. Run the plugin's native Attendees CSV exporter for each occurrence ID with the **Confirmed** filter. The initial export under the default Needs attention filter returned no attendee rows; explicitly selecting Confirmed returned one row per occurrence. CSV assertions checked names, dates, zero price, and no row crossing between dates.

| Occurrence | Native export | Expected and observed attendee |
| --- | --- | --- |
| February 1 (ID 5) | [Date 1 CSV](attendees-date-1.csv) | Fixture Alder only, $0.00, Approved |
| February 2 (ID 6) | [Date 2 CSV](attendees-date-2.csv) | Fixture Birch only, $0.00, Approved |

SHA-256: `67fa1ae164ca7b5adb8ede1bb3ee743868bed30d0b688b86cacdf7ad595a4e54` (date 1); `fb5c5f1135f225bb14c415c6f723eed0e4598fb3d7d2d4b677eae0539621bd88` (date 2). The native exporter adds a UTF-8 BOM and uses the same basename for both occurrence exports; the evidence files were renamed to distinguish them.

This verifies zero-price bookings and distinct staff exports without Pro in the tested configuration. It does **not** verify the public guest form, a no-account RSVP experience, confirmation emails, or any managed host's configuration. The free ticket booking path should not be confused with a feature named “Free RSVP” on a pricing page. The [plugin listing](https://wordpress.org/plugins/events-manager/) and [recurrence documentation](https://wp-events-plugin.com/documentation/recurring-events/) describe the components separately.

#### WordPress follow-up: logged-out visitor registrations

On December 21, 2026, a fresh, local WordPress 7.2 instance with free Events Manager 7.10.2, PHP 8.5.13 and Playground’s SQLite integration completed the public guest flow. This was a separate fixture from the MySQL check above. The plugin generated two occurrences in one recurrence set (ID 1), each with its own $0 registration. **Allow guest bookings** and **No-User Booking Mode** were enabled, and **Approval Required** was off. Guest bookings alone can create accounts; the No-User option is what prevented that here. Outbound WordPress HTTP and mail delivery were disabled.

Two fresh Chromium sessions had no WordPress login cookie. Each submitted the actual event page’s booking form for one date and displayed “Booking successful.” WordPress user count stayed at one (the fixture administrator), and booking count rose from zero to two. In a separate authenticated staff session, each occurrence’s confirmed Attendees view showed its own visitor. The test submitted the plugin’s native CSV export action with those filters and the staff form’s nonce; it did not write a replacement exporter.

| Occurrence | Native export | Only attendee |
| --- | --- | --- |
| February 1, 2027 (ID 2) | [Guest-form date 1 CSV](guest-attendees-date-1.csv) | Guest Aspen, $0.00, Approved |
| February 2, 2027 (ID 3) | [Guest-form date 2 CSV](guest-attendees-date-2.csv) | Guest Rowan, $0.00, Approved |

The [machine-readable record](guest-booking-verification.json) includes runtime versions, account and booking counts, filters, and SHA-256 checksums. Both files contain exactly one attendee row and only synthetic names. This verifies no-account registration through the local public form and distinct exports. It does not verify mail delivery, a managed host’s configuration, or Wix.

#### Wix Events

Wix documents [recurring RSVP events and date selection](https://support.wix.com/en/article/wix-events-creating-a-recurring-event-2644272), [opening individual dates in the dashboard](https://support.wix.com/en/article/wix-events-managing-your-events), and [exporting the guest list for the selected event](https://support.wix.com/en/article/wix-events-exporting-your-guest-list-or-order-list). The [Wix Events guest API](https://dev.wix.com/docs/api-reference/business-solutions/events/registration/event-guests/introduction) also describes selecting guests by event ID. Together these are good evidence the workflow should work; they are not proof that two exports are disjoint under a particular Wix plan. The dashboard required sign-in, so no test series, RSVPs, or CSVs were created on Wix. Do not treat Wix as a failure or declare a cheapest Wix tier from this check.

**Decision:** WordPress is a stronger candidate than the model-only runs could establish for this exact workflow. The local WordPress public-form check now also passes. A signed-in non-production Wix site is still needed for the same two-export test. This still does not make Playground the right surface for platform discovery.
