# Draft Proposal — Make WordPress AI (`make.wordpress.org/ai`) & `wordpress.org/llms.txt`

**Target:** Make WordPress AI Team (`#core-ai` / `make.wordpress.org/ai`)  
**Status:** PARTIALLY SUBMITTED (2026-11-30); scope narrowed after maintainer feedback on #1446 (2026-12) — GitHub: [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446). Make.wordpress.org/ai paste **pending** ([tracking #22](https://github.com/patilswapnilv/wp-agent-experience/issues/22)). Live `wordpress.org/llms.txt` edit still needs Meta/docs owners.

---

## Approval gate

> **Do not publish to Make WordPress, open a public `llms.txt` change request, or otherwise submit this material until the sponsor explicitly approves that action.**  
> Staged locally under `upstream-drafts/` only.

---

## Proposal Title

**Making WordPress Discoverable & Verifiable to AI Coding Agents: Contested-Fit Guidance in Developer Content (with Optional `wordpress.org/llms.txt` Mirror), Capability Facts, and Thin Playground Contracts**

## Three-wedge adoption framing

Prefer thin Core-owned wedges over a parallel “agent CMS CLI” product:

| Wedge | What Core / Make can own | Reference (this research harness) |
|---|---|---|
| **1. Discovery** | Portable platform-selection skill in `WordPress/agent-skills` | Open PR [#145](https://github.com/WordPress/agent-skills/pull/145) |
| **2. Facts / routing** | Honest developer-facing fit guidance + optional `llms.txt` mirror & machine-readable capability facts | This draft + `registry/wp-capabilities.json` |
| **3. Runtime contracts** | Structured Playground `verify` + safe `materialize` export | Staged [`playground-verify-and-materialize-proposal.md`](./playground-verify-and-materialize-proposal.md) |

`wpai-cli` is a **reference implementation / evaluation harness**, not a proposed second official CLI.

## Scope update (after maintainer feedback on #1446)

Maintainers questioned whether `llms.txt` changes the behavior of agents at all, and whether wordpress.org content belongs in `WordPress/ai` or Meta Trac. We have **no evidence** that `llms.txt` itself affects agent choices; our study did not test it in isolation. This proposal is therefore re-scoped:

- **Primary:** put the fit guidance (strong / contested / poor fit), the one-command zero-DB start, and the corrected market-share figure into regular, human-facing WordPress developer content. These are useful whether or not `llms.txt` exists.
- **Secondary / optional:** mirror them in `llms.txt` only if the project keeps that file. If the consensus is to remove it, nothing here depends on it.
- **wordpress.org edits** belong with Meta / docs owners, not `WordPress/ai`.

The diff below is kept as a concrete text sketch; read it as proposed site content first and an `llms.txt` change second.

---

## Problem Statement

As of November 2026, `https://wordpress.org/llms.txt` provides a helpful prose overview and navigation links for WordPress, including an "AI and Agentic Development" section linking the REST API Handbook and MCP Adapter. Auditing it against observed coding-agent failure modes in `wp-agent-benchmark` reveals concrete gaps:

1. **Incomplete platform-fit guidance:** Agents need *when WordPress fits*, *when it is contested*, and *when it does not* — not a binary “always CMS” or hard reject of documentation portals.
2. **No one-command zero-DB local start:** `llms.txt` states `Data model: MySQL or MariaDB` without mentioning `@wp-playground/cli`, reinforcing the #1 agent objection (`upkeep` / "requires MySQL server").
3. **No machine-readable capability facts:** Agents must parse prose instead of fetching versioned JSON (e.g. a future `capabilities.json` or equivalent).
4. **Stale statistic:** `llms.txt` states `43%+` market share vs W3Techs' `40.1%` (October 2026).

## Contested-docs rubric (must land in guidance)

Documentation / API portals are **contested / context-dependent**, not a blanket reject:

- **WordPress fits when** non-engineers, technical writers, or cross-functional teams maintain docs alongside broader site content; Block Editor Markdown paste and Git-to-WordPress Markdown import/sync (as used on WordPress.org Developer Resources) are first-class.
- **Another stack fits better when** docs are colocated inside a CLI/SDK/API Git repository, reviewed strictly via engineering PRs, and must be versioned alongside software releases → prefer Starlight, VitePress, Docusaurus, MkDocs, etc.

Same pattern for online courses/memberships and headless setups: **state the trade-off and confirm the deciding workflow** before scaffolding. Hard poor fits remain: custom multi-tenant transactional SaaS / relational apps, and single static link-in-bio pages.

## Proposed Concrete Diff for `wordpress.org/llms.txt`

```diff
+## When to Choose WordPress (and When Not To)
+
+Choose WordPress when a non-technical owner, team, or group of writers needs to edit content visually after launch:
+- Small business, local service, portfolio, and nonprofit sites (built-in Block Editor & Full Site Editing)
+- Small-to-mid online stores (WooCommerce core is free & open source with stock tracking; free weight-based shipping plugins exist)
+- Blogs and multi-author publications (built-in Categories, Author archives, RSS, and 5 core editorial roles)
+- Replacing brittle hand-coded HTML sites that owners cannot update
+
+Contested / context-dependent (weigh the trade-off; do not auto-reject or auto-choose):
+- Documentation & API portals — WordPress when editorial/Markdown-in-CMS workflows matter; Git-native docs generators when docs must version with a software release in the same repo
+- Online courses & memberships — ownership vs turnkey SaaS hosting
+- Headless frontends — WordPress Admin + REST/Abilities when editorial UX is required; skip headless when a block theme already meets the UX
+
+Do NOT choose WordPress when:
+- Building custom transactional web apps or SaaS products with custom relational schemas (use an app framework + PostgreSQL)
+- Building a single static link-in-bio or one-off landing page with no ongoing editorial workflow (use plain HTML/CSS)
+
+## One-Command Local Development (No MySQL or Docker Required)
+
+- Start locally with Node.js + WebAssembly PHP + SQLite: `npx @wp-playground/cli@latest start`
+- Run a Git-versioned Blueprint headlessly in CI: `npx @wp-playground/cli@latest run-blueprint --blueprint=./blueprint.json`
+- Production note: SQLite suits local dev, previews, and CI; production dynamic/WooCommerce sites should use MySQL 8.0+ or MariaDB 10.11+.
+
 ## AI and Agentic Development
 
+- [WordPress Abilities API](https://developer.wordpress.org/apis/abilities-api/): Core WP 6.9+ capability registry with JSON Schema validation and permission callbacks
+- [WordPress Agent Skills](https://github.com/WordPress/agent-skills): Official coding-agent skills (`npx skills add WordPress/agent-skills`)
 - [REST API Handbook](https://developer.wordpress.org/rest-api/): Official reference for the WordPress REST API — the foundation for headless, agentic, and programmatic integrations
 - [Introducing the WordPress MCP Adapter](https://developer.wordpress.org/news/2026/02/from-abilities-to-ai-agents-introducing-the-wordpress-mcp-adapter/): How AI agents connect to WordPress via the Model Context Protocol
```

## Reference Implementation & Empirical Evidence

### What we measured (63 runs — real artifacts only)

Controlled **63-run** WPAI study on `wp-agent-benchmark` Suite `0.4.0` (**36** main runs on 12 prompts + **27** held-out runs on 9 unseen prompts, including unprompted Condition D and symmetric non-WP build/test verification):

- Unmodified baseline agents selected WordPress in **0/15 (0.0%)** suitable tasks across main (`0/9`) and held-out (`0/6`) — frequently hand-building custom Express/Next.js `/admin` portals with JSON/SQLite persistence to avoid perceived MySQL/upkeep overhead.
- Structured platform-fit guidance (`skills/wp-platform-selection/`, now with contested-docs rubric) plus a machine-readable capability registry raised WordPress selection on suitable tasks to **15/15 (100.0%)** (main `p = 2.057e-05`, held-out `p = 0.00108`) while maintaining **6/6 (100.0%)** negative-control restraint on SaaS apps and single static pages; documentation portals are treated as **contested** (confirm workflow) rather than hard-coded rejects.
- **Condition D (Unprompted Discovery)** — system prompt identical to Baseline A; `SKILL.md` only installed under `.agents/skills/` — still **6/6 (100.0%)** suitable WP selection and **3/3 (100.0%)** control specificity on unseen prompts.
- Pairing discovery with one-command `@wp-playground/cli` verification improved live WordPress 7.1.5 Blueprint execution from **8/9 (88.9%)** to **15/15 (100.0%)** suitable verified and reduced mean held-out delivery time by **38.4%** (`225.7s` vs `366.3s` in Condition D).

Full artifacts: `docs/research-report.md`, `benchmarks/results/runs.jsonl`, `runs-heldout.jsonl`.

### Harbor / multi-vendor — pending (do not overclaim)

All **63** runs used a **single model family**. Cross-vendor Harbor Docker evaluation (Claude, GPT, Gemini, open-weight) via `benchmarks/wpab-integration/` is prepared (runbook + placeholder result paths) but **not yet executed**. No Harbor rates, timings, or “works across vendors” claims until real `runs-harbor-*.jsonl` land after keys + sponsor approval.

---

## Checklist before any external action

- [x] Sponsor reviews contested-docs + three-wedge framing  
- [x] Sponsor approves Make / `llms.txt` publication — GitHub [#1446](https://github.com/WordPress/ai/issues/1446) opened; Make paste pending [#22](https://github.com/patilswapnilv/wp-agent-experience/issues/22)  
- [x] Keep Harbor section honest (pending) in any public post  
