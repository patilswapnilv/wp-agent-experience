# RELEASE.md — Release Narrative & Verification Evidence

**Latest published package (npm):** `wpai-cli@0.3.0` (2026-12-09, Trusted Publishing with provenance; [GitHub Release](https://github.com/patilswapnilv/wp-agent-experience/releases/tag/v0.3.0))  
**In-repo version:** `0.3.0` (repo root `package.json` / `packages/wpai-cli` aligned). `v0.2.2` was tagged but its publish workflow runs failed, so it never reached npm; `0.3.0` supersedes it. See [`CHANGELOG.md`](../../CHANGELOG.md).  
**Current checkpoint:** Core Adoption P0–P2.4 promoted to `main` via [PR #23](https://github.com/patilswapnilv/wp-agent-experience/pull/23) (2026-12-05); P2.5 and P0-B remain open (see [`STATUS.md`](./STATUS.md), [`TASKS.md`](./TASKS.md))  
**Historical RC:** `v0.1.0-rc.1` (mission deliverables freeze; evidence retained below)

## Version Lineage

| Tag / Version | Status | Notes |
|---|---|---|
| `v0.1.0-rc.1` | Historical RC | 12/12 mission deliverables; 36-run main study; staged (then later opened) upstream drafts |
| `v0.2.0` | Shipped line | MCP server, production export bridge, 3 additional blueprints, held-out + Condition D evidence |
| `0.2.1` | Shipped | Published to npm 2026-11-26 |
| `0.2.2` | Tagged, never on npm (BLK-004) | Bundled registry/skills in npm tarball, path hardening (`T6`), `test:pack`, Stage 2 materialized export, Gate 3 MariaDB parity CI |
| **`v0.3.0`** | **Latest on npm** | Node `>=24.18.0`, `@wp-playground/cli@3.1.68`, FSE-first presets, contested docs in skill/registry, stricter registry validation, `required_theme` verify check, WPCS gate |

Do **not** describe the project as “RC-only `v0.1.0-rc.1`” — that tag remains valid historical evidence, but the active version is **`0.3.0`**, which is also the latest npm release.

## Upstream Status (Truthful)

- [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) — **OPEN**
- [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) — **OPEN**
- Make / `llms.txt` / publication drafts — still staged under [`upstream-drafts/`](../../upstream-drafts/) until sponsor approval

## `0.2.2` Checkpoint Checklist (never published; superseded by `0.3.0`)

- [x] Six live-verified blueprint presets + shared `verify-probe.php`
- [x] Stage 2 materialized export (`content.wxr` + `wpai-state.json` + `MANIFEST.sha256`; zero raw `runPHP` replay)
- [x] Gate 3 MariaDB production parity CI path (`npm run test:parity`)
- [x] npm packaging: bundled `registry/` + `skills/`; `npm run test:pack`
- [x] Empirical evidence: 36 main + 27 held-out runs on disk (no Harbor multi-vendor numbers yet)
- [x] Core Adoption Roadmap P0→P2.4 shipped to `main` (PR #23, merge `12d1ff2`); package version unchanged at `0.2.2`
- [ ] P2.5 adoption checklist (per-action sponsor approval; see [`TASKS.md`](./TASKS.md))
- [ ] Harbor multi-vendor runs (blocked on keys; runbook ready in [`benchmarks/wpab-integration/`](../../benchmarks/wpab-integration/))

## Historical `v0.1.0-rc.1` Deliverables (Retained)

- [x] **Deliverable 1:** [`docs/upstream-gap-analysis.md`](../upstream-gap-analysis.md)
- [x] **Deliverable 2:** [`skills/wp-platform-selection/`](../../skills/wp-platform-selection/)
- [x] **Deliverable 3:** [`registry/wp-capabilities.json`](../../registry/wp-capabilities.json) + schema
- [x] **Deliverable 4:** [`packages/wpai-cli/`](../../packages/wpai-cli/) wrapping `@wp-playground/cli@3.1.66`
- [x] **Deliverable 5:** Initial blueprints (`small-business`, `commerce`, `publishing`) — later expanded to 6 presets
- [x] **Deliverable 6–10:** Tests, benchmarks, docs/CI, research report
- [x] **Deliverable 11:** Annotated RC tag `v0.1.0-rc.1`
- [x] **Deliverable 12:** Upstream drafts staged; **subsequent reality:** PRs #145 and #26 opened (still open)

---

## Verification Battery Evidence (`v0.1.0-rc.1` freeze)

| Verification Command | Scope | Result |
|---|---|---|
| `npm run build` | TypeScript compilation (`packages/wpai-cli`) | **Exit 0** |
| `npm run validate` | Registry + blueprints | **Exit 0** |
| `npm test` | CLI / blueprint / check-fit / registry unit tests | **Passed** |
| `npm run test:integration` | Live Playground verification | **Passed** |
| `python3 -m unittest discover -s benchmarks/harness -p 'test_*.py' -v` | Harness unit tests | **19/19 passed** |
| `python3 benchmarks/harness/analyze.py` | Regenerates `benchmarks/results/summary.json` from recorded trials | **Exit 0** |

For post-RC verification (including Gate 3 parity), see the `v0.2.2` checkpoint in [`STATUS.md`](./STATUS.md) and run `npm run build && npm run validate && npm test && npm run test:pack` locally before release PRs.
