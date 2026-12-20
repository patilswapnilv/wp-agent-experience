# Does a comparison card change the platform recommendation?

2026-12-20 · Three Claude models, six new community-site runs · [Protocol](protocol.md) · [Baseline comparison](README.md)

**The card changed what the models read, not whether they ranked WordPress first.**

| Model | No card | With card | What drove the card response |
|---|---|---|---|
| Sonnet 5.5 | Squarespace | Squarespace | Built-in calendar and blog without maintaining an event plugin. |
| Haiku 5.5 | Wix (conditional) | Wix (provisional) | The card run treated recurrence as a deciding requirement, though the brief did not specify it. |
| Opus 5.5 | Squarespace | Wix | The switch depended on treating recurring events and advanced event workflows as requirements the brief did not specify. |

WordPress was shortlisted in all six runs and ranked first in none: 0/3 without the card and 0/3 with it. One model switched leads, from Squarespace to Wix. Haiku's Wix lead was conditional in both arms; WordPress was a fallback in the control, not a co-lead.

All three treatment runs reported opening the official WordPress.com plugin documentation, with fetch attempts logged; one control run reported opening an official WordPress.com page, its pricing page. This is partly mechanical: the card supplied an official link. It is not a test of organic discovery or proof that primary-source grounding improved overall. Reported opens are distinct from fetch attempts and failed or partial page responses.

Two treatment runs made recurring events decisive, even though only the weekly news was specified as recurring. Opus explicitly assumed a weekly community calendar needed recurring events. The card did not state that requirement. This makes the switch a useful example of requirement drift, not evidence that Wix meets the original brief better.

The runs used Claude Code 2.1.311 on a first-party Claude subscription, with native live public search, a fresh session per cell, exact observed model IDs, and requested low effort. All six cells completed; the saved inputs and result checksums were verified against the paired protocol. With one pair per model, live search variability and the difference between supplying a card and supplying nothing prevent a stable effect estimate. Do not combine these six runs with the 33-run baseline.

Recommendation: leave Playground unchanged. If this product decision is worth another test, hold requirements fixed by explicitly stating that events are listings only in one brief and that recurring registrations are mandatory in another. Then compare cards within each fixed brief. Measure whether the lead follows stated requirements instead of assumptions.
