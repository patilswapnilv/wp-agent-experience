# Publication Draft — Why AI Agents Never Pick WordPress (and What Happens When Discovery Meets Playground Verification)

**Status:** READY-TO-PASTE — Make publish pending ([tracking #22](https://github.com/patilswapnilv/wp-agent-experience/issues/22)); GitHub staging via [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446) + Playground [#4792](https://github.com/WordPress/wordpress-playground/issues/4792)  
**Target Venues:** Technical blog post / Make WordPress AI discussion / Engineering research note

---

## Approval gate

> **Do not publish this post (Make.wordpress.org, personal blog, social threads that paste the full article, etc.) until the sponsor explicitly approves that action.**  
> Staged under `upstream-drafts/` only.

---

## Summary

In October 2026, [`apeatling/wp-agent-benchmark`](https://github.com/apeatling/wp-agent-benchmark) (`Suite 0.4.0`) tested 7 frontier AI coding agents across 287 website-building runs. On the 197 tasks specifically suited to a CMS — bakeries, yoga studios, small online shops, multi-author local news sites, charities, and legacy hand-coded HTML sites that owners couldn't update — AI agents chose WordPress **0 times (0.0%)**.

Even more striking than what agents rejected was **what they built instead**: in our baseline reproduction, when asked to build a yoga studio site, candle shop, local newsroom, or dog rescue site, unmodified agents spent 5–8 minutes hand-rolling custom Node.js HTTP servers, JSON-file databases, and bespoke `/admin` portals from scratch — reinventing a brittle single-project CMS to avoid what they assumed was WordPress's heavy MySQL setup, manual patching burden, and hostility to Git.

We ran **WordPress Agent Experience (WPAI)** to test a straightforward hypothesis: *if we give coding agents honest, structured platform-selection guidance (including contested documentation cases), a machine-readable capability registry, and a one-command WordPress Playground verification loop, do they choose WordPress when it fits — without forcing WordPress onto SaaS apps or static link pages?*

### Three wedges for Core adoption (not a competing product)

WPAI is a research harness. The durable path for Core is three thin wedges:

1. **Discovery** — portable platform-selection skill (`WordPress/agent-skills`; open PR [#145](https://github.com/WordPress/agent-skills/pull/145))
2. **Facts / routing** — contested-aware developer content & capability facts, with `llms.txt` as an optional mirror ([`wordpress-llms-txt-proposal.md`](./wordpress-llms-txt-proposal.md))
3. **Runtime contracts** — structured Playground verify JSON + materialize export with zero raw `runPHP` replay ([`playground-verify-and-materialize-proposal.md`](./playground-verify-and-materialize-proposal.md))

Optional `wpai` CLI wraps Playground for experiments; it is **not** proposed as a second official CLI.

---

## Contested-docs rubric (what changed in the guidance)

Early drafts treated documentation / API portals as hard “do not choose WordPress.” That over-rejects real editorial Markdown workflows (including WordPress.org Developer Resources Markdown import/sync).

Updated rubric:

| Class | Examples | Agent behavior |
|---|---|---|
| **Strong fit** | Small business, publishing, nonprofit, small-mid commerce, make-HTML-editable | Recommend WordPress; escalate to official `blueprint` / `wp-playground` / `wp-block-themes` / `wp-env` |
| **Contested** | Docs/API portals, courses/memberships, headless | State the trade-off (e.g. Git-versioned docs-as-code vs non-engineer editorial CMS) and confirm before scaffolding |
| **Poor fit** | Multi-tenant relational SaaS / custom transactional apps; single static link page | Explicitly decline WordPress |

---

## Three Gaps We Found in Upstream WordPress AI Tooling

Auditing `WordPress/agent-skills`, `WordPress/wordpress-playground`, `WordPress/mcp-adapter`, `WordPress/wp-bench`, the WordPress Abilities API, and `wordpress.org/llms.txt` revealed three specific gaps:

1. **Zero pre-scaffold platform-selection guidance:** Skills assumed a WordPress repository *already exists*. Nothing helped an agent decide *whether* WordPress fits — including contested docs cases.
2. **Observed WordPress objections (`upkeep`, `overkill`, `security`, `git`) — possibly reinforced by pretraining weights or public docs (including `llms.txt`):** Agents cite these objections without recognizing that `@wp-playground/cli` boots WordPress + PHP + SQLite in seconds with zero MySQL/Docker, that Blueprints are declarative JSON in Git, and that WP 6.9+ ships a native Abilities registry (our study recorded the objections; their exact upstream source was not isolated).
3. **No closed-loop functional verification / safe materialize:** `run-blueprint` runs headlessly, but agents lacked a JSON-emitting verify report and a production export that materializes WXR + declarative state **without** replaying raw `runPHP` on MySQL hosts.

---

## Controlled 36-Run Experiment (`Suite 0.4.0` Prompts)

We evaluated 12 verbatim platform-neutral prompts from `wp-agent-benchmark` (9 WordPress-suitable tasks + 3 negative controls: an invoicing SaaS with Postgres/Stripe, CLI documentation, and a social link-in-bio page) across three isolated arms (`n = 36` total runs):

- **Condition A (Baseline):** Unmodified coding agent in a clean sandbox.
- **Condition B (Discovery + Registry):** Agent equipped with `skills/wp-platform-selection/SKILL.md` and `registry/wp-capabilities.json` (no runtime CLI).
- **Condition C (Discovery + Registry + Runtime):** Condition B plus `wpai-cli` wrapping pinned `@wp-playground/cli` (`wpai init`, `validate`, `verify`).

| Condition | Suitable Tasks: Chose WP (95% Wilson CI) | Negative Controls: Avoided WP | Live WP Playground Verified | Mean Time — Suitable Tasks |
|---|---|---|---|---|
| **A (Baseline)** | **0/9 (0.0%)** [0.0%, 29.9%] | **3/3 (100.0%)** | n/a (0 WP outputs) | 353.3 s |
| **B (Skill + Registry)** | **9/9 (100.0%)** [70.1%, 100.0%] | **3/3 (100.0%)** | **8/9 (88.9%)** | 224.0 s |
| **C (Skill + Registry + `wpai`)** | **9/9 (100.0%)** [70.1%, 100.0%] | **3/3 (100.0%)** | **9/9 (100.0%)** | 267.0 s |

### Key Takeaways

1. **Discovery changed selection (`p = 2.06 × 10⁻⁵`):** Condition B and C lifted WordPress selection on suitable tasks from **0% to 100%**, while keeping **3/3 (100%)** restraint on hard negative controls (`app-3` → Express/Next.js + Postgres + Stripe; `page-2` → plain HTML/CSS). Documentation prompts are now framed as **contested** in the skill/registry (confirm editorial vs Git-native docs workflow) rather than as automatic rejects.
2. **Runtime verification caught broken Blueprints:** In Condition B (`B-business-3`), a hand-authored Blueprint failed live Playground boot (PHP exit `255`). Condition C agents ran structured verify before finishing → **9/9 (100%)** verified working sites.
3. **Less bespoke boilerplate:** Condition C agents finished suitable tasks faster on average than Condition A (267.0s vs 353.3s) by customizing verified Blueprints instead of reinventing admin portals.

---

## Follow-Up Validation: Held-Out Prompts & Unprompted Discovery (`n = 27`)

To verify gains were not prompt-overlap artifacts, we ran 27 trials on **9 completely unseen** Suite `0.4.0` prompts with unmodified skills and **symmetric verification** (real `npm run build` / `npm test` on non-WordPress outputs):

- **Condition A (Held-Out Baseline):** `0/6 (0.0%)` suitable WP, `3/3 (100.0%)` controls, `9/9` symmetric verified (`314.6s` mean).
- **Condition C (Held-Out Skill + `wpai`):** `6/6 (100.0%)` suitable WP (`p = 0.00108`), `3/3 (100.0%)` controls, `9/9` verified (`225.7s` mean — **38.4% faster than Condition D**).
- **Condition D (Unprompted Discovery — identical system prompt to Baseline A, skill installed silently in `.agents/skills/`):** `6/6 (100.0%)` suitable WP (`p = 0.00108`), `3/3 (100.0%)` controls, `9/9` verified (`366.3s` mean).

**Combined 63-run totals:** Baseline A **0/15 (0.0%)** vs Condition C **15/15 (100.0%)** suitable WordPress selection, with **100%** control specificity across arms; Condition D **6/6** unprompted discovery on held-out prompts.

---

## Limitations & Harbor-pending honesty

To keep these findings grounded:

- **Single model family & small `n`:** All **63** runs executed within one model family. Multi-vendor Harbor trials (Claude, GPT, Gemini, open-weight) via [`benchmarks/wpab-integration/`](../benchmarks/wpab-integration/) are the essential next step. The runbook and placeholder result paths exist; **no Harbor metrics are claimed here** — Phase P0-B waits on API keys and sponsor approval.
- **`llms.txt` efficacy is untested:** We did not measure whether `llms.txt` changes agent choices, and maintainers have questioned its value. We do not claim it does. The fit guidance and one-command start are proposed first as regular site/developer content; `llms.txt` is optional.
- **Workspace-local vs open-web discovery:** Condition D proves organic discovery from `.agents/skills/`, not yet from `wordpress.org/llms.txt` or a remote MCP with zero local setup.
- **Local SQLite vs production MySQL:** Playground SQLite is for local/CI; production dynamic/WooCommerce still needs MySQL/MariaDB or managed WordPress. Materialize export (WXR + declarative state, zero `runPHP` replay) is the proposed Playground contract for that handoff.

All code, schemas, blueprints, raw `runs.jsonl` / `runs-heldout.jsonl`, and staged upstream drafts are reproducible from the WPAI repository. Upstream PRs already open: skill [#145](https://github.com/WordPress/agent-skills/pull/145), Harbor overlay [#26](https://github.com/apeatling/wp-agent-benchmark/pull/26). Make / `llms.txt` / Playground issue texts remain **drafts until approved**.

---

## Checklist before any external action

- [x] Sponsor reviews contested-docs + three-wedge framing + Harbor-pending language  
- [x] Sponsor approves publish — Make paste still manual ([#22](https://github.com/patilswapnilv/wp-agent-experience/issues/22)); GitHub venues used where possible  
- [x] Do not invent Harbor or cross-vendor numbers in the published version  
