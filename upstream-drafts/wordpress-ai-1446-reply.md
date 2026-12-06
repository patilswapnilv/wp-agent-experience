# Draft — Reply to `WordPress/ai#1446` (jeffpaul + justlevine)

**Status:** DRAFT — NOT POSTED. Requires explicit sponsor approval before posting.
**Context:** [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446), comments of 2026-12-02 (jeffpaul) and 2026-12-03 (justlevine).

---

## Proposed reply

Thanks both, and good question on placement.

**Where this belongs.** You're right that wordpress.org content is a Meta/WordPress.org matter, not something `WordPress/ai` owns. I'm happy to move the `wordpress.org`-specific parts to Meta Trac (or close them here and link the Trac ticket). I'd keep what is relevant to this repo's scope (Abilities / MCP Adapter / Agent Skills discovery) here. Tell me which you prefer and I'll do the move.

**On whether `llms.txt` is the right lever.** That's a fair challenge and I don't have evidence that `llms.txt` itself changes agent behavior. Our 63-run study did not test `llms.txt` in isolation. What it tested was a skill + capability registry + Playground verify, within a single model family. So I'm not claiming the file is effective, and I'd rather not over-sell it.

I agree with the underlying point: if agents decide poorly, the primary fix is the content they actually read. So I'd narrow the proposal to things that are valuable regardless of `llms.txt`:

1. Make the **"when WordPress fits / is contested / is a poor fit"** guidance and the **one-command zero-DB start** (`npx @wp-playground/cli@latest start`) part of the regular developer-facing documentation and landing content.
2. Fix the **stale market-share figure** (`43%+` vs. W3Techs `40.1%`, Oct 2026) wherever it appears.
3. Treat `llms.txt` changes as optional and secondary. If the consensus in #918 is to remove it, that is fine by me; these content changes don't depend on it.

**Measurement (re jeffpaul's question to @apeatling).** The benchmark can measure the effect of docs/content changes on WordPress selection. I can't claim an effect in advance. Our results are single-model-family only; the multi-vendor Harbor runs are not done yet.

Happy to re-scope the issue title/body to match once you confirm the preferred home.

---

## Notes for the sponsor
- Posting this is an external action; nothing has been posted.
- Alternative: skip the reply and instead edit the issue body to narrow scope. Say which.
- Consistent with `STATUS.md`: Make post is still pending via issue #22.
