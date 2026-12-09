# Upstream Contribution & Publication Drafts

> [!IMPORTANT]
> **Governance Policy:** Drafts in this directory are staged for sponsor review before any *new* external submission.
> Explicit sponsor approval is still required before opening additional upstream PRs/issues, Make WordPress posts, or public blog articles.
>
> **Current upstream reality (do not claim “nothing submitted”):**
> - [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) — **OPEN** (portable `wp-platform-selection` skill)
> - [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) — **OPEN** (WPAI Harbor overlay / evaluation integration)
> - [`WordPress/wordpress-playground#4792`](https://github.com/WordPress/wordpress-playground/issues/4792) — **OPEN** (structured verify JSON + materialize export; P1.4 submitted 2026-11-30)
> - [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446) — **OPEN** (`wordpress.org/llms.txt` contested-fit + Playground one-command proposal; P1.5 GitHub staging)
> - [`patilswapnilv/wp-agent-experience#22`](https://github.com/patilswapnilv/wp-agent-experience/issues/22) — **OPEN** (Make/AI publish pending — ready-to-paste bodies; no WordPress.org session in this environment)

## Staged Draft Inventory

1. [`wordpress-agent-skills-pr.md`](./wordpress-agent-skills-pr.md) — Working notes / PR body for `WordPress/agent-skills` (live PR: **#145**, open). Keep in sync with local skill when reviewers request changes.
2. [`wp-agent-benchmark-pr.md`](./wp-agent-benchmark-pr.md) — Working notes / PR body for `apeatling/wp-agent-benchmark` (live PR: **#26**, open). Refresh with Harbor evidence only after real multi-vendor runs land.
3. [`wordpress-llms-txt-proposal.md`](./wordpress-llms-txt-proposal.md) — Make AI / `wordpress.org/llms.txt` proposal with contested-docs rubric, 63-run evidence, Harbor-pending honesty, and three-wedge adoption framing. **Submitted to GitHub:** [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446). **Make.wordpress.org/ai paste still pending** ([tracking #22](https://github.com/patilswapnilv/wp-agent-experience/issues/22)).
4. [`publication-post-draft.md`](./publication-post-draft.md) — Technical research post: contested-docs rubric, verified 63-run results (36 main + 27 held-out), Condition D, three-wedge framing, Harbor-pending limitations. **Make publish pending** ([tracking #22](https://github.com/patilswapnilv/wp-agent-experience/issues/22) has ready-to-paste body).
5. [`playground-verify-and-materialize-proposal.md`](./playground-verify-and-materialize-proposal.md) — Playground CLI proposal: structured verify JSON report + materialize export (WXR + declarative state; zero raw `runPHP` replay); frames `wpai` as reference implementation only. **Submitted:** [`WordPress/wordpress-playground#4792`](https://github.com/WordPress/wordpress-playground/issues/4792).
6. [`playground-blueprint-gallery.md`](./playground-blueprint-gallery.md) — Official-ready **small-business** + **publishing** gallery packaging (WordPress naming, no `wpai-*` branding). **Not submitted** — approval required before gallery/examples PR.

## Sponsor Approval Checklist (Before Further External Actions)

- [x] Open PR #145 to `WordPress/agent-skills` (status: **open** — further pushes / re-review still need approval).
- [x] Open PR #26 to `apeatling/wp-agent-benchmark` (status: **open** — Harbor evidence refresh still needs approval).
- [x] Open Playground issue from verify/materialize draft → [#4792](https://github.com/WordPress/wordpress-playground/issues/4792) (2026-11-30; sponsor-approved P1.4).
- [x] Advance Make / `llms.txt` materials → GitHub [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446) + Make tracking [#22](https://github.com/patilswapnilv/wp-agent-experience/issues/22) (2026-11-30; sponsor-approved P1.5). **Manual Make paste still required.**
- [ ] Confirm repository visibility / license expectations for linking reproducible artifacts from upstream PRs.
- [ ] Approve Harbor multi-vendor runs (keys) and any subsequent #26 evidence refresh.
- [ ] Sponsor pastes Make/AI post from [#22](https://github.com/patilswapnilv/wp-agent-experience/issues/22) and coordinates developer-content updates (plus optional `wordpress.org/llms.txt` mirror if kept) with Meta/docs owners.
- [ ] Approve opening a Playground **gallery / examples PR** from `playground-blueprint-gallery.md`.
- [ ] Approve any follow-up Playground **PR** after #4792 design agreement (issue only was approved).
