# STATUS.md — Mission Status Log

## Checkpoint — `0.3.1` Prep: Launch Assets, `wpai install-skill` & Outreach Kit (2026-12-09)

- **Version:** Root `package.json`, `packages/wpai-cli/package.json`, `package-lock.json`, `packages/wpai-cli/src/paths.ts`, and `CHANGELOG.md` bumped `0.3.0` → `0.3.1`.
- **README visual placeholders replaced:** Generated [`docs/assets/results-chart.svg`](../../docs/assets/results-chart.svg) directly from `benchmarks/results/summary.json` + `summary-heldout.json` via [`scripts/generate-results-chart.py`](../../scripts/generate-results-chart.py) (with `--check` drift test in `benchmarks/harness/test_harness.py`), and recorded [`docs/assets/quickstart.gif`](../../docs/assets/quickstart.gif) from live Playground WASM execution via [`scripts/generate-quickstart-gif.py`](../../scripts/generate-quickstart-gif.py).
- **One-command skill installer (`wpai install-skill`):** Added [`packages/wpai-cli/src/skill-install.ts`](../../packages/wpai-cli/src/skill-install.ts) + CLI subcommand supporting `--agent <agents|claude|cursor|codex|antigravity|opencode|all>`, `--global`, `--dir`, `--dest`, `--force`, `--dry-run`, and `--json`, automatically bundling `references/wp-capabilities.json` alongside `SKILL.md`.
- **Outreach & launch kit staged locally:** Added [`docs/internal/LAUNCH-KIT.md`](./LAUNCH-KIT.md) (WP media/newsletter pitches, Show HN post, 5-post X/Bluesky thread, LinkedIn post, and MCP/Skill directory listings; **unsubmitted**, zero external posts sent).
- **Verified:** Node 24 build + `npm run validate` + `62/62` Node unit tests + `npm run test:pack` + `20/20` Python harness tests all green.

---

## Checkpoint — `wpai-cli@0.3.0` Released (2026-12-09)

- **Released:** release PR [#38](https://github.com/patilswapnilv/wp-agent-experience/pull/38) merged to `main` (`4fad689`); annotated tag `v0.3.0` pushed; [publish run](https://github.com/patilswapnilv/wp-agent-experience/actions/runs/48361586456) passed the release gate and published `wpai-cli@0.3.0` via npm Trusted Publishing (OIDC) with SLSA provenance. [GitHub Release v0.3.0](https://github.com/patilswapnilv/wp-agent-experience/releases/tag/v0.3.0).
- **Verified:** `npm view wpai-cli version` → `0.3.0`; `npx wpai-cli@0.3.0 check-fit "website for my bakery"` → `recommended` from a clean directory; quickstart `init --name` → `verify` passes.
- **Known:** npm installs report 8 transitive `npm audit` advisories (`ws`/`qs`) via `@wp-playground/cli@3.1.68`; root overrides cover repository installs only.
- **BLK-004 resolved.**

---

## Checkpoint — Release Promotion `develop` → `main` for `0.3.0` (2026-12-09)

- **Shipped:** [PR #38](https://github.com/patilswapnilv/wp-agent-experience/pull/38) merged to `main` (`4fad689`): `wpai-cli` `0.3.0` release promotion (37 commits, 51 files: `#26`–`#29`, `#31`–`#37`, `#39`, `#40`, and expanded CLI/Harbor unit tests `937c4fb`). CI on both the PR and post-merge `main` (run `48360406200`): Build/Validate/Unit (Linux & macOS), PHPCS (WPCS), Live WordPress Playground Verification, and Production Parity (MariaDB + WordPress) all passed; local Node 24 validation + `59/59` Node unit tests + `test:pack` + `19/19` harness + `13/13` Harbor condition tests green.
- **Version & npm truth:** Root and `packages/wpai-cli` on `main` are at `0.3.0`. Tagged `v0.3.0` on `4fad689` and published to npm the same day (see the Released checkpoint above and [`RELEASE.md`](./RELEASE.md)).
- **Branches:** `develop` re-synced with `main` (`4fad689`) via `docs/post-release-closeout-0.3.0`.
- **Still open:** P2.5 (per-action sponsor approval: #26 refresh, Playground follow-up PR, gallery PR, Make post via #22), P0-B (Harbor multi-vendor runs, blocked on API keys), Final checkpoint.

---

## Checkpoint — Productization & `0.3.0` Release Prep (2026-12-09)

- **Repo presentation:** README rewritten for a first-time developer audience (plain-language hero, results-with-caveats, 3-command quickstart, demo/chart placeholders). Internal process files moved from the repo root to `docs/internal/`.
- **Node:** single source of truth `.nvmrc` (`24`) used by every CI/publish job; `engines.node` stays `>=24.18.0` (floor set by `@php-wasm/*@3.1.68`).
- **Version:** root + `wpai-cli` bumped `0.2.2` → `0.3.0` (minor: Node floor raised from `>=22`, FSE preset rewrite, stricter registry validation). `CHANGELOG.md` added. **Not tagged or published**; BLK-004 still blocks npm publish.

## Checkpoint — Release Promotion `develop` → `main` (2026-12-05)

- **Shipped:** [PR #23](https://github.com/patilswapnilv/wp-agent-experience/pull/23) merged to `main` (`12d1ff2`): Core Adoption P0–P2.4 (10 commits, 130 files). CI on the PR: Build/Validate/Unit, PHPCS (WPCS), Live Playground Verification, MariaDB Production Parity all passed; local `npm test` 45/45 and `npm run validate` valid. CodeRabbit skipped (over 100-file limit), so no automated review.
- **Version:** `wpai-cli` / root remain `0.2.2`; no npm publish performed.
- **Branches:** `develop` re-synced with `main` via `docs/post-release-closeout`.
- **Still open:** P2.5 (per-action sponsor approval: #26 refresh, Playground follow-up PR, gallery PR, Make post via #22), P0-B (Harbor multi-vendor runs, blocked on API keys), Final checkpoint.

---
## Checkpoint — Core Adoption P1.3 PHPCS + Publishing Authorship (2026-12-02)

- **P1.3:** Shipped WPCS/PHPCS gate — root `composer.json` + `composer.lock` (`wp-coding-standards/wpcs`), `phpcs.xml.dist` scoped to `packages/wpai-cli/src/php` and `blueprints/*/wp-content`, `composer`/`npm` `lint:php`, CI job **PHPCS (WPCS)**. `./vendor/bin/phpcs` exits **0**. `vendor/` gitignored; lockfile committed.
- **Production Parity fix:** Publishing glue remaps article authors after `importWxr` (Playground assigned posts to admin); targets `maya_editor` / `david_author` / `priya_contributor` by slug so MariaDB authorship assertion passes.
- **Left alone:** P0-B (keys) and P2.5 (sponsor approval). Local Docker unavailable — parity confirmation via CI after push.

---

## Checkpoint — Core Adoption P2.1–P2.4 (2026-11-30)

- **P2.1:** Public repositioning — three thin wedges (discovery skill, llms.txt/facts, Playground verify/materialize); `wpai` as research/reference CLI; MCP matrix (Playground MCP vs mcp-adapter vs `wpai mcp`) in `README.md`, `docs/architecture.md`, `packages/wpai-cli/README.md`.
- **P2.2:** Staged [`upstream-drafts/playground-blueprint-gallery.md`](../../upstream-drafts/playground-blueprint-gallery.md) (cleaned small-business + publishing; WordPress naming). **Approval required before gallery/examples PR.**
- **P2.3:** `small-business` Ability `wpai/get-business-info` meta aligned to mcp-adapter (`public` / `mcp` / annotation hints); architecture §4 documents the demo path.
- **P2.4:** `engines.node` → `>=24.18.0` (root + `wpai-cli`); CI Node **24**; `ENVIRONMENT.md` / `BLOCKERS.md` BLK-000 resolved; registry Playground `requires_node` updated. No reliance on ignoring `EBADENGINE`.
- **Did not start P2.5** external pushes.

---

## Checkpoint — Core Adoption P1.4 / P1.5 Submitted (2026-11-30)

- **P1.4 (submitted):** Opened [`WordPress/wordpress-playground#4792`](https://github.com/WordPress/wordpress-playground/issues/4792) — structured `verify` JSON reports + safe Blueprint `materialize` export; `wpai` framed as reference only. Duplicate search found no prior equivalent issue.
- **P1.5 (maximally advanced):** No WordPress.org / Make session available (`make.wordpress.org` bot-403; no WP credentials). Published durable GitHub staging as [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446) (`llms.txt` contested-fit + Playground one-command). Opened Make-publish tracking [`#22`](https://github.com/patilswapnilv/wp-agent-experience/issues/22) with ready-to-paste Post A (research) + Post B (`llms.txt`) bodies.
- **Still manual for sponsor:** Paste Make/AI post from #22; land live `wordpress.org/llms.txt` with Meta/docs owners.
- **Did not touch:** `WordPress/agent-skills#145`, `blueprints/` (FSE already on branch). Inventory updated in [`upstream-drafts/README.md`](../../upstream-drafts/README.md).

---

## Checkpoint — Core Adoption P1.2 Complete (2026-11-30)

- **P1.2:** All 6 presets rewritten FSE-first under `blueprints/<preset>/`:
  - Block themes in `wp-content/themes/<slug>/` (`theme.json`, templates, parts, `functions.php`)
  - Reviewable mu-plugins in `wp-content/mu-plugins/`
  - Starter content via `content.wxr` + `importWxr`; `runPHP` limited to front-page / `wp_navigation` / role / boilerplate-delete glue
  - Blueprint steps: `setSiteOptions` → `activateTheme` → `importWxr` → glue `runPHP` (no `installTheme` against auto-mounted theme paths — that hung Playground)
  - `verify.json` gains `required_theme`; probe + export exclude Playground runtime `wordpress-importer`; `wpai init` mounts sibling `wp-content`
- **Verified:** `npm run validate` + `npm test` (45/45) + `npm run test:integration` (**9/9**) green.
- **Generator:** `scripts/generate-fse-presets.py` (re-runnable). Did not start P1.3 PHPCS.

---

## Checkpoint — Core Adoption P0.2 Complete (2026-11-30)

- **P0.2:** Synced contested-docs skill onto `WordPress/agent-skills#145` head `patilswapnilv:feat/wp-platform-selection` at **`4b989a05db1359123f698d0a96fe31dcaf380cc1`** (regular push from `9d9db1b`). PR remains **OPEN** (not merged).
- **PR actions:** Comment + review-thread reply stating contested-docs evidence-based sync; `@flexseth` remains on requested reviewers (also `agent-skills-maintainers` team). Formal `RequestReviews` API is forbidden for fork authors without write on `WordPress/agent-skills`.
- **Scope:** Updated upstream `skills/wp-platform-selection/SKILL.md` only (decision-matrix / evidence-facts / evals already matched). Did not add WPAI-only `evaluate-fit.mjs`. Did not touch Make posts or other upstreams.
- **Next:** Await `#145` review; continue P1.2 FSE-first blueprints. Harbor live runs only after keys + approval.

---

## Checkpoint — Core Adoption P1.4 / P1.5 Drafts (2026-11-30)

- **Active board:** [`TASKS.md`](./TASKS.md) Core Adoption Roadmap (P0 → P1 → P2).
- **P1.4:** Staged [`upstream-drafts/playground-verify-and-materialize-proposal.md`](../../upstream-drafts/playground-verify-and-materialize-proposal.md) — structured verify JSON + materialize export; `wpai` as reference only. **Approval required before Playground issue/PR.**
- **P1.5:** Refreshed [`wordpress-llms-txt-proposal.md`](../../upstream-drafts/wordpress-llms-txt-proposal.md) and [`publication-post-draft.md`](../../upstream-drafts/publication-post-draft.md) with contested-docs rubric, 63-run evidence, Harbor-pending honesty, three-wedge framing. **Approval required before Make / public publish.**
- **Inventory:** [`upstream-drafts/README.md`](../../upstream-drafts/README.md) lists all five staged drafts.
- **Did not touch:** `registry/` or `skills/` (owned elsewhere). No external publishes.

---

## Checkpoint — Core Adoption P1.1 Complete (2026-11-30)

- **Active board:** [`TASKS.md`](./TASKS.md) Core Adoption Roadmap (P0 → P1 → P2). Harbor multi-vendor agent trials remain blocked on API keys (Phase P0-B).
- **Package / version truth:** `wpai-cli@0.2.1` is the latest version on npm; `0.2.2` is in-repo and unreleased; `v0.1.0-rc.1` is historical RC evidence only ([`RELEASE.md`](./RELEASE.md)).
- **Upstream truth:** [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) and [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) are **OPEN**. Remaining Make / `llms.txt` / publication drafts stay staged under [`upstream-drafts/`](../../upstream-drafts/) until sponsor approval.
- **P1.1 (this checkpoint):** Registry `blueprint_preset` maps aligned to all 6 presets — `nonprofit-org`→`nonprofit`, `make-editable`→`migration`, `course-membership`→`course` (was `small-business` / `commerce`). `registry_version` bumped to `0.1.1`. Schema enum + `validateRegistry` semantic check enforce known presets. Contested `developer-docs` behavior from P0.1 unchanged (`blueprint_preset: null`).
- **P0.1 / P0.3 / P0.4:** Contested-docs skill sync, governance truthfulness, and Harbor runbook prep already landed.
- **Next:** P1.2 FSE-first blueprint rewrite (start `small-business`). P0.2 (#145 push) still blocked on approval. Harbor live runs only after keys + approval.

---

## Checkpoint — Core Adoption P0.1 Complete (2026-11-30)

- **Active board:** [`TASKS.md`](./TASKS.md) Core Adoption Roadmap (P0 → P1 → P2). Harbor multi-vendor agent trials remain blocked on API keys (Phase P0-B).
- **Package / version truth:** `wpai-cli@0.2.1` is the latest version on npm; `0.2.2` is in-repo and unreleased; `v0.1.0-rc.1` is historical RC evidence only ([`RELEASE.md`](./RELEASE.md)).
- **Upstream truth:** [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) and [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) are **OPEN**. Remaining Make / `llms.txt` / publication drafts stay staged under [`upstream-drafts/`](../../upstream-drafts/) until sponsor approval.
- **P0.1 (this checkpoint):** Local skill synced to `WordPress/agent-skills#145` @ `9d9db1b` evidence-based contested-docs wording. `developer-docs` moved from `not_recommended_for` → `contested_for` in [`registry/wp-capabilities.json`](../../registry/wp-capabilities.json); `evaluate-fit` / `check-fit` tests updated. Skill escalates to `blueprint` / `wp-playground` / `wp-block-themes` / `wp-env`; `wpai` optional. Nonprofit/course/migration preset remaps deferred to P1.1.
- **P0.3 / P0.4:** Governance truthfulness + Harbor runbook prep already landed.
- **Next:** Ask approval before any push/re-review on #145 (P0.2) → then P1 craft items. Harbor live runs only after keys + approval.

---

## Checkpoint — Core Adoption Roadmap In Progress (2026-11-29)

- **Active board:** [`TASKS.md`](./TASKS.md) Core Adoption Roadmap (P0 → P1 → P2). Work proceeds in locked order; Harbor multi-vendor agent trials remain blocked on API keys (Phase P0-B).
- **Package / version truth:** `wpai-cli@0.2.1` is the latest version on npm; `0.2.2` is in-repo and unreleased; `v0.1.0-rc.1` is historical RC evidence only ([`RELEASE.md`](./RELEASE.md)).
- **Upstream truth:** [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) and [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) are **OPEN**. Remaining Make / `llms.txt` / publication drafts stay staged under [`upstream-drafts/`](../../upstream-drafts/) until sponsor approval. Do not claim “nothing submitted.”
- **P0.3 (this checkpoint):** Governance docs updated for truthful PR/version status (`upstream-drafts/README.md`, `RELEASE.md`, `STATUS.md`, `TASKS.md`; `README.md` accuracy only).
- **P0.4:** Harbor overlay runbook hardened in [`benchmarks/wpab-integration/`](../../benchmarks/wpab-integration/); placeholder Harbor result paths documented under [`benchmarks/results/`](../../benchmarks/results/). No live Harbor agent trials; no fabricated Harbor metrics.
- **Concurrent work:** Skill/registry sync (P0.1) may land separately under `skills/` / `registry/` — do not conflict with those edits from this meta/Harbor track.
- **Next:** Complete P0.1 locally → ask approval before any push/re-review on #145 (P0.2) → then P1 craft items. Harbor live runs only after keys + approval.

---

## Checkpoint `v0.2.2` — Stage 2 Materialized Export & Gate 3 MariaDB Parity Complete (2026-11-28T08:15Z)

- **Stage 2 Hybrid Materialized Export (`#2`, `packages/wpai-cli/src/export.ts`):**
  - Boots Blueprints with `runPHP` / `runPHPWithOptions` / `importWxr` steps inside isolated WordPress Playground WASM (`@wp-playground/cli@3.1.66`) and extracts `content.wxr`, declarative `wpai-state.json` (allowlisted options, slug-based `page_on_front_slug` / `page_for_posts_slug`, non-admin editorial users without passwords, local media attachment & `_thumbnail_id` manifest, custom DB table guard), changed `wp-content/` files (excluding Playground SQLite drop-ins and core defaults), `MANIFEST.sha256` (`T2`), PHP SHA-256 inventory in `DEPLOY.md`, and `scanSecretTokens()` warnings (`T5`) — with **zero raw `runPHP` replay** on production.
  - Preserves offline `--mode static` (`exportForProduction`) and fail-safe preflight refusal on host-level untranslatable operations unless `--allow-partial` is passed.
- **Shared Verification Probe & Gate 3 MariaDB Production Parity CI (`packages/wpai-cli/src/php/verify-probe.php`, `scripts/test-production-parity.mjs`, `.github/workflows/ci.yml`):**
  - Extracted standalone `verify-probe.php` shared across `wpai verify` (Playground WASM) and `wpai verify-target` / `wp eval-file` (MySQL/MariaDB + live HTTP checks).
  - Live-verified all 6 presets (`small-business`, `commerce`, `publishing`, `nonprofit`, `course`, `migration`) end-to-end on real **MariaDB 10.11 + WordPress 7.1.5 (PHP 8.3 + Apache + WP-CLI)**: `6/6` passed `MANIFEST.sha256`, `setup.sh --dry-run`, `setup.sh --yes`, `verify-probe.php`, live Apache HTTP 200 checks (`/`, required pages, `/wp-json/...`), editorial authorship mapping, and second-run `setup.sh --yes` idempotency.
- **Full Verification Battery:** `41/41` Node unit tests + `npm run test:pack` + `9/9` live Playground integration tests + `6/6` MariaDB production parity & idempotency tests + `19/19` Python harness unit tests passing (`0` failures).

---

## Checkpoint `v0.2.0` — Tracks 1, 2, and 3 Complete (2026-11-26T14:07Z)

### Track 1: Bulletproof the Evidence (Complete)
- **Held-Out Prompt Suite:** Fetched all 16 unseen `apeatling/wp-agent-benchmark` Suite `0.4.0` prompts + unmodified fixtures (`editable-1`, `editable-3`, `docs-3`) into `benchmarks/prompts-heldout.json`.
- **Pre-Test OOD `evaluate-fit.mjs` Diagnostic (unmodified):** `15/16` (`93.8%`) — `9/10` suitable recall, `6/6` control specificity (`course-2` and `page-1` returned `needs_clarification`).
- **27-Run Held-Out + Condition D Study** (`benchmarks/results/runs-heldout.jsonl`, `summary-heldout.json`, symmetric build/test verification enabled):
  - **Condition A (Held-Out Baseline):** `0/6 (0.0%)` suitable WP, `3/3 (100.0%)` controls, `9/9` symmetric verified (`314.6s` mean).
  - **Condition C (Held-Out Skill + `wpai`):** `6/6 (100.0%)` suitable WP (`p = 0.00108`), `3/3 (100.0%)` controls, `9/9` verified (`225.7s` mean — **38.4% faster than Condition D**).
  - **Condition D (Held-Out Unprompted Discovery — 100% identical system prompt to Condition A, skill installed silently in `.agents/skills/`):** `6/6 (100.0%)` suitable WP (`p = 0.00108`), `3/3 (100.0%)` controls, `9/9` verified (`366.3s` mean).
- **Combined 63-Run Totals:** Baseline A `0/15 (0.0%)` vs Condition C `15/15 (100.0%)` vs Unprompted Condition D `6/6 (100.0%)`, with `100%` control specificity across all arms.
- **CLI Fix from Real Data:** Added sibling `wp-content/themes/*`, `wp-content/plugins/*`, and `wp-content/mu-plugins/` auto-mounting to `wpai verify`.

### Track 2: Staged Upstream Contributions (Refreshed & Ready for Sponsor Approval)
- Updated all 4 drafts in `upstream-drafts/` (`wordpress-agent-skills-pr.md`, `wp-agent-benchmark-pr.md`, `wordpress-llms-txt-proposal.md`, `publication-post-draft.md`) and `upstream-drafts/README.md` with the 63-run held-out + Condition D + symmetric verification evidence.
- **Governance Gate Respected:** Zero external PRs opened, zero visibility/license changes made without explicit sponsor approval.

### Track 3: Productize `wpai` (`v0.2.0`, Complete)
- **Native MCP Server (`wpai mcp`):** Zero-dependency JSON-RPC 2.0 over stdio server exposing 6 tools (`wpai_check_fit`, `wpai_catalog`, `wpai_init`, `wpai_validate`, `wpai_verify`, `wpai_export`) and 2 resources (`wpai://registry/capabilities`, `wpai://skill/platform-selection`).
- **Production Handoff Bridge (`wpai export`):** Extracts `wp-content/` themes/plugins/mu-plugins from blueprints + generates executable WP-CLI `setup.sh` and `DEPLOY.md` MySQL/managed-hosting checklist.
- **3 New Live-Verified Blueprint Presets:** `blueprints/nonprofit/`, `blueprints/course/`, and `blueprints/migration/` (all 6 presets validated and live-verified on WordPress `7.1.5` + PHP `8.3.36` + Abilities API).
- **Full Test Suite:** `25/25` Node unit tests + `6/6` blueprint validations + `19/19` Python harness unit tests passing (`0` failures).

---

## Checkpoint Final — `v0.1.0-rc.1` Release Candidate & 36/36 Experiments Complete (T+5.3h | 2026-11-26T13:00Z)

### Completed Deliverables (12/12 Complete)
1. **Upstream Technical Gap Analysis** (`docs/upstream-gap-analysis.md`): Audited all 7 upstream repos/docs + `wordpress.org/llms.txt`.
2. **Portable Platform-Selection Skill** (`skills/wp-platform-selection/`): `SKILL.md`, `references/decision-matrix.md`, `references/evidence-facts.md`, and `scripts/evaluate-fit.mjs` (12/12 accuracy across 9 suitable + 3 negative-control prompts).
3. **Machine-Readable Capability Registry** (`registry/wp-capabilities.json` + Draft 2020-12 JSON Schema): Validated via AJV.
4. **Minimal TypeScript CLI** (`packages/wpai-cli/`): Wraps pinned `@wp-playground/cli@3.1.66` (`init`, `validate`, `boot`, `verify`, `catalog`, `check-fit`, `validate-registry`, `--json`).
5. **Reproducible Blueprints** (`blueprints/small-business/`, `commerce/`, `publishing/`): Validated and live-verified on WordPress `7.1.5` + PHP `8.3.36` + SQLite + Abilities API (`WP_Ability`).
6. **Automated Verification Tests**: `19/19` Node unit tests + `4/4` live WordPress Playground integration tests + `19/19` Python harness unit tests passing (`0` failures).
7. **Benchmark Integration** (`benchmarks/`): 12 verbatim `Suite 0.4.0` prompts, unmodified `editable-2` fixture, ported `detect.py`, `wpab-integration/` Docker overlay, and schema-verified `benchmarks/results/wpab-choose-export.jsonl`.
8. **36 Controlled Experiments** (`benchmarks/results/runs.jsonl`, `summary.json`, `artifact-manifest.json`):
   - **Condition A (Baseline):** `0/9` (`0.0%`) suitable chose WordPress; `3/3` (`100.0%`) control specificity.
   - **Condition B (Skill + Registry):** `9/9` (`100.0%`, `+100.0 pp`, Fisher one-sided `p = 2.057e-05`) suitable chose WordPress; `3/3` (`100.0%`) control specificity; `8/9` (`88.9%`) live Playground verified (`B-business-3` failed at Blueprint step #16 with PHP exit code `255`).
   - **Condition C (Skill + Registry + `wpai`):** `9/9` (`100.0%`, `+100.0 pp`, Fisher one-sided `p = 2.057e-05`) suitable chose WordPress; `3/3` (`100.0%`) control specificity; `9/9` (`100.0%`) live Playground verified.
9. **Reproducible Documentation & CI**: `README.md`, `docs/architecture.md`, `.github/workflows/ci.yml`.
10. **Research Report** (`docs/research-report.md`): Complete quantitative & qualitative analysis + 10 explicit threats to validity / limitations.
11. **Tested Release Candidate** (`RELEASE.md`, tag `v0.1.0-rc.1`): Full test battery verified exit `0`.
12. **Draft Upstream Contributions** (`upstream-drafts/`): `wordpress-agent-skills-pr.md`, `wp-agent-benchmark-pr.md`, `wordpress-llms-txt-proposal.md`, and `publication-post-draft.md` staged locally (**unsubmitted**).

### Current Tasks
- Mission deliverables complete ahead of the `2026-11-29T07:42:25Z` deadline; awaiting sponsor review.

### Evidence & Repository Links
- Repository: `https://github.com/patilswapnilv/wp-agent-experience`
- Release Tag: `v0.1.0-rc.1`
- Empirical Data: `benchmarks/results/runs.jsonl`, `benchmarks/results/summary.json`, `docs/research-report.md`


### Blockers
- None blocking release.

### Next Milestone
- Optional sponsor-approved external actions (see below).

### Decisions Required from Sponsor (Optional)
1. **Upstream Submissions:** Approve if you would like any of the 4 staged drafts in `upstream-drafts/` submitted to `WordPress/agent-skills`, `apeatling/wp-agent-benchmark`, or `make.wordpress.org/ai`.

---

## Checkpoint 0 — Mission Launch & Environment Verification (T+0h | 2026-11-26T07:47Z)

### Completed Deliverables
- Environment audit completed (`ENVIRONMENT.md`): Node v22.23.5, npm 12.2.2, pnpm 12.21.0, Python 3.12.16, PHP 8.3.6, Git, GitHub CLI (`patilswapnilv`), full network access to GitHub, npm, and WordPress.org.
- Initial upstream repository reconnaissance completed across all 5 GitHub repositories (`apeatling/wp-agent-benchmark`, `WordPress/agent-skills`, `WordPress/wordpress-playground`, `WordPress/mcp-adapter`, `WordPress/wp-bench`) plus `developer.wordpress.org/apis/abilities-api/`, `make.wordpress.org/ai/`, and `wordpress.org/llms.txt`.
- Key upstream baseline confirmed: `apeatling/wp-agent-benchmark` October 2026 batch (`Suite 0.4.0`, 287 runs, 7 frontier agents) shows **0/197 (0.0%)** WordPress selection on WordPress-suitable tasks; `WordPress/agent-skills` has 20 skills and **zero** platform-selection skills.
- Persistent state files initialized.
