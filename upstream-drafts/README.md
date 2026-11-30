# Upstream Contribution & Publication Drafts

> [!IMPORTANT]
> **Governance Policy:** Drafts in this directory are staged for sponsor review before any *new* external submission.
> Explicit sponsor approval is still required before opening additional upstream PRs/issues, Make WordPress posts, or public blog articles.
>
> **Current upstream reality (do not claim “nothing submitted”):**
> - [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) — **OPEN** (portable `wp-platform-selection` skill)
> - [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) — **OPEN** (WPAI Harbor overlay / evaluation integration)
>
> Remaining Make / `llms.txt` / publication materials below remain **local drafts only** until approved.

## Staged Draft Inventory

1. [`wordpress-agent-skills-pr.md`](./wordpress-agent-skills-pr.md) — Working notes / PR body for `WordPress/agent-skills` (live PR: **#145**, open). Keep in sync with local skill when reviewers request changes.
2. [`wp-agent-benchmark-pr.md`](./wp-agent-benchmark-pr.md) — Working notes / PR body for `apeatling/wp-agent-benchmark` (live PR: **#26**, open). Refresh with Harbor evidence only after real multi-vendor runs land.
3. [`wordpress-llms-txt-proposal.md`](./wordpress-llms-txt-proposal.md) — Draft `make.wordpress.org/ai` proposal + concrete diff to improve `wordpress.org/llms.txt` for agent platform discovery (**not yet submitted**).
4. [`publication-post-draft.md`](./publication-post-draft.md) — Technical research post summarizing verified 63-run empirical results (36 main + 27 held-out), Condition D organic discovery, symmetric verification, and honest limitations (**not yet published**).

## Sponsor Approval Checklist (Before Further External Actions)

- [x] Open PR #145 to `WordPress/agent-skills` (status: **open** — further pushes / re-review still need approval).
- [x] Open PR #26 to `apeatling/wp-agent-benchmark` (status: **open** — Harbor evidence refresh still needs approval).
- [ ] Confirm repository visibility / license expectations for linking reproducible artifacts from upstream PRs.
- [ ] Approve push / re-request review on #145 after local skill sync.
- [ ] Approve Harbor multi-vendor runs (keys) and any subsequent #26 evidence refresh.
- [ ] Approve Post / Make materials: `llms.txt` proposal and technical write-up.
