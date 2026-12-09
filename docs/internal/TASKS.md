# TASKS.md — WPAI Execution Board

**Priority Rule:** Never compromise P0 for P1 or P2.  
**Active board:** Core Adoption Roadmap (below). P0–P2.4 promoted to `main` in PR #23 (2026-12-05), and `wpai-cli` `0.3.0` promoted to `main` in [PR #38](https://github.com/patilswapnilv/wp-agent-experience/pull/38) (`4fad689`, 2026-12-09) and published to npm as `wpai-cli@0.3.0` (tag `v0.3.0`; `BLK-004` resolved); P2.5, P0-B and Final remain open. Historical mission board retained at the bottom (complete).

---

## Active — Core Adoption Roadmap (P0 → P1 → P2)

Operating rules: external pushes/PRs/issues/Make posts require per-action sponsor approval. Harbor multi-vendor agent trials wait for keys (P0-B). No fabricated benchmark numbers.

### P0 — Make upstream mergeable + Harbor prep

- [x] **P0.1** Sync local skill/registry/`evaluate-fit` with `WordPress/agent-skills#145` evidence-based wording (docs contested) — documentation/API portals moved from hard `not_recommended` → `contested`; wpai softened in favor of `blueprint` / `wp-playground` / `wp-block-themes` / `wp-env`
- [x] **P0.2** Push / re-request review on [#145](https://github.com/WordPress/agent-skills/pull/145) — pushed `4b989a0` to `patilswapnilv:feat/wp-platform-selection`; PR comment + thread reply; `@flexseth` already on requested reviewers (fork author cannot call `RequestReviews` on base repo)
- [x] **P0.3** Fix meta/governance docs for truthfulness (`upstream-drafts/README.md`, `RELEASE.md`, `STATUS.md`, `TASKS.md`, `README.md` accuracy) — in-repo version was `0.2.2` at P0.3 completion (now `0.3.0`; latest on npm is `0.2.1`); #145 and #26 **OPEN**
- [x] **P0.4** Harden Harbor overlay runbook + placeholder result paths (`benchmarks/wpab-integration/`, `benchmarks/results/`) — **no live paid agent runs**

### P1 — WordPress craft + upstreamable wedges

- [x] **P1.1** Align registry `blueprint_preset` maps to all 6 presets + bump version (`nonprofit-org`→`nonprofit`, `make-editable`→`migration`, `course-membership`→`course`; registry `0.1.1`)
- [x] **P1.2** FSE-first rewrite of all 6 blueprints (theme.json, WXR, file mu-plugins) — `activateTheme` + mounts; `required_theme`; export excludes runtime importer; integration **9/9**
- [x] **P1.3** Add WPCS/PHPCS + i18n/escape hygiene and CI gate for bundled PHP
- [x] **P1.4** Draft + open Playground issue — [`WordPress/wordpress-playground#4792`](https://github.com/WordPress/wordpress-playground/issues/4792) (verify JSON + materialize export; `wpai` reference only). Follow-up **PR** still needs separate approval after design bikeshed.
- [x] **P1.5** Refresh drafts + advance publish — GitHub [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446); Make paste **pending** via tracking [`#22`](https://github.com/patilswapnilv/wp-agent-experience/issues/22) (ready-to-paste bodies; no Make session in agent env)

### P2 — Positioning & adoption

- [x] **P2.1** Reposition README/architecture/`wpai-cli` README: three wedges + MCP matrix; `wpai` as research/reference CLI
- [x] **P2.2** Stage official-ready small-business + publishing gallery draft (`upstream-drafts/playground-blueprint-gallery.md`) — **ask before gallery PR**
- [x] **P2.3** Abilities/MCP Adapter demo path in `small-business` (mcp-oriented `meta` + architecture note)
- [x] **P2.4** Align Node engines/CI to `>=24.18.0` with `@php-wasm` pins; retire EBADENGINE workaround
- [ ] **P2.5** Execute adoption checklist with per-action approval (incl. #26 refresh)

### P0-B — Harbor multi-vendor evidence (keys required)

- [ ] **P0-B** Run Harbor multi-vendor trials after keys provided; update research report with **real** data only — **blocked on keys**

### Final

- [ ] **Final checkpoint** Full verification battery + STATUS/TASKS closeout

---

## Historical — Mission Deliverables (Complete through `v0.2.2`)

**Board Status:** Original P0/P1/P2 mission deliverables completed and verified (`v0.1.0-rc.1` → `v0.2.2`).

### Historical P0 — Core Mission (Must Deliver)

- [x] **T0.1** Verify remote environment, GitHub auth, network, and orchestration capabilities (`ENVIRONMENT.md`)
- [x] **T0.2** Initialize persistent repository state (`MISSION.md`, `AGENTS.md`, `ENVIRONMENT.md`, `TASKS.md`, `STATUS.md`, `DECISIONS.md`, `BLOCKERS.md`, `EXPERIMENTS.md`, `RELEASE.md`)
- [x] **T0.3** Complete WordPress Playground CLI smoke test (`@wp-playground/cli@3.1.66`) and verify WordPress 7.1.5 + PHP 8.3.36 + SQLite + Abilities API runtime (`WP_Ability` native)
- [x] **T0.4** Complete Deliverable 1: Upstream technical gap analysis covering all 7 upstream repos/docs + `wordpress.org/llms.txt` (`docs/upstream-gap-analysis.md`)
- [x] **T0.5** Complete Deliverable 3: Machine-readable WordPress capability registry + JSON Schema Draft 2020-12 + AJV validator (`registry/`)
- [x] **T0.6** Complete Deliverable 2: Portable platform-selection agent skill (`skills/wp-platform-selection/`)
- [x] **T0.7** Complete Deliverable 4: Minimal TypeScript CLI wrapping official `@wp-playground/cli` (`packages/wpai-cli/`) with `init`, `validate`, `boot`, `verify`, `catalog`, `check-fit`, `validate-registry`
- [x] **T0.8** Complete Deliverable 5 (core): First verified reproducible blueprint (`blueprints/small-business/`)
- [x] **T0.9** Complete Deliverable 6 (core): Automated unit (`19/19`) + functional WordPress Playground verification tests (`4/4`)
- [x] **T0.10** Complete Deliverable 7: Benchmark integration with `apeatling/wp-agent-benchmark` (12 verbatim prompts, ported deterministic detector, functional verifier, `19/19` Python unit tests, `wpab` overlay & `choose-run` schema exporter)
- [x] **T0.11** Execute pilot + P0 controlled experiment batch (Conditions A, B, C) and verify artifact inspection pipeline

### Historical P1 — Full Experimental Evidence, Blueprints & Upstream Drafts

- [x] **T1.1** Complete Deliverable 5 (full): Commerce (`blueprints/commerce/`) and Publishing (`blueprints/publishing/`) blueprints + live WordPress Playground verification
- [x] **T1.2** Complete Deliverable 8: Full 36 controlled experiments (12 prompts × 3 conditions A/B/C, including 3 negative controls) with real saved artifacts (`benchmarks/results/runs.jsonl`, `summary.json`, `artifact-manifest.json`, `wpab-choose-export.jsonl`)
- [x] **T1.3** Complete Deliverable 9: Reproducible documentation (`README.md`, `docs/architecture.md`) and GitHub Actions CI (`.github/workflows/ci.yml`)
- [x] **T1.4** Complete Deliverable 10: Empirical research report (`docs/research-report.md`) with actual evidence, Fisher's exact tests, artifact inspection, threats to validity, and honest limitations
- [x] **T1.5** Complete Deliverable 12: Draft upstream contributions (`upstream-drafts/`) — PRs #145 and #26 later opened (still open); Make/publication drafts remain staged

### Historical P2 — Release Candidate & Polish

- [x] **T2.1** Complete Deliverable 11: Verified release candidate (`v0.1.0-rc.1`), full test suite pass, clean packaging audit (`RELEASE.md`)
- [x] **T2.2** Final sponsor summary report with repository links, evidence table, and approval requests for any external/upstream actions
- [x] **T2.3** Complete Stage 2 Materialized Export (`#2`) and Gate 3 MariaDB Production Parity & Idempotency CI (`v0.2.2`)
