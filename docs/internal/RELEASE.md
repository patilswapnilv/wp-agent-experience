# RELEASE.md — Release Narrative & Verification Evidence

**Latest published package (npm):** `wpai-cli@0.3.0` (2026-12-09, Trusted Publishing with provenance; [GitHub Release](https://github.com/patilswapnilv/wp-agent-experience/releases/tag/v0.3.0))  
**Current `main` version:** `0.3.0` — promoted to `main` via [PR #38](https://github.com/patilswapnilv/wp-agent-experience/pull/38) (`4fad689`, 2026-12-09; repo root `package.json` / `packages/wpai-cli` aligned), tagged `v0.3.0` and published to npm by [publish run 48361586456](https://github.com/patilswapnilv/wp-agent-experience/actions/runs/48361586456). `v0.2.2` was tagged earlier but its publish workflow runs failed, so it never reached npm; `0.3.0` supersedes it. See [`CHANGELOG.md`](../../CHANGELOG.md).  
**Current checkpoint:** `wpai-cli@0.3.0` released (2026-12-09; `BLK-004` resolved); P2.5 and P0-B remain open (see [`STATUS.md`](./STATUS.md), [`TASKS.md`](./TASKS.md))  
**Historical RC:** `v0.1.0-rc.1` (mission deliverables freeze; evidence retained below)

## Version Lineage

| Tag / Version | Status | Notes |
|---|---|---|
| `v0.1.0-rc.1` | Historical RC | 12/12 mission deliverables; 36-run main study; staged (then later opened) upstream drafts |
| `v0.2.0` | Shipped line | MCP server, production export bridge, 3 additional blueprints, held-out + Condition D evidence |
| `0.2.1` | Shipped | Published to npm 2026-11-26 |
| `0.2.2` | Tagged, never on npm (BLK-004) | Bundled registry/skills in npm tarball, path hardening (`T6`), `test:pack`, Stage 2 materialized export, Gate 3 MariaDB parity CI |
| `v0.3.0` | Shipped on npm (promoted via [PR #38](https://github.com/patilswapnilv/wp-agent-experience/pull/38), tag on `4fad689`) | Node `>=24.18.0` (`.nvmrc`), `@wp-playground/cli@3.1.68`, FSE-first presets, `wpai export --dry-run` (`T7`), `wpai validate <dir>`, contested docs in skill/registry, stricter registry validation, `required_theme` verify check, WPCS gate, macOS CI, Harbor A–D condition spec, product-facing `README.md` & `CHANGELOG.md` |
| **`v0.3.1`** | **Active release (`0.3.1`)** | `wpai install-skill` one-command skill + registry installer (`--agent`, `--global`, `--dir`, `--dest`, `--force`, `--dry-run`, `--json`), README quickstart GIF + 63-run results SVG chart & drift check |

Do **not** describe the project as “RC-only `v0.1.0-rc.1`” — that tag remains valid historical evidence, while the active release line is **`0.3.1`**.

## Upstream Status (Truthful)

- [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) — **OPEN** (portable `wp-platform-selection` skill)
- [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) — **OPEN** (WPAI Harbor overlay / evaluation integration)
- [`WordPress/wordpress-playground#4792`](https://github.com/WordPress/wordpress-playground/issues/4792) — **OPEN** (structured verify JSON + materialize export proposal)
- [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446) — **OPEN** (`wordpress.org/llms.txt` contested-fit + Playground one-command proposal; Make/AI paste tracked in [`#22`](https://github.com/patilswapnilv/wp-agent-experience/issues/22))
- Gallery-ready Blueprints (`small-business` + `publishing`) — staged under [`upstream-drafts/playground-blueprint-gallery.md`](../../upstream-drafts/playground-blueprint-gallery.md) until sponsor approval

## `0.3.0` Release Promotion & Publish Checklist (PR #38 → `main`)

- [x] Root `package.json`, `packages/wpai-cli/package.json`, `package-lock.json`, and `packages/wpai-cli/src/paths.ts` aligned at `0.3.0`
- [x] [`CHANGELOG.md`](../../CHANGELOG.md) `0.3.0` entry finalized and promoted to `main` via [PR #38](https://github.com/patilswapnilv/wp-agent-experience/pull/38) (`4fad68909833f5603de63087840b1123cc72fba1`)
- [x] Full CI verification passed on `0.3.0` (Build/Validate/Unit on Linux + macOS, PHPCS WPCS, Live WordPress Playground Verification, MariaDB Production Parity)
- [x] **npm publish (`BLK-004` resolved):** maintainer configured npm Trusted Publishing for `publish.yml`; annotated tag `v0.3.0` on `4fad68909833f5603de63087840b1123cc72fba1` triggered [publish run 48361586456](https://github.com/patilswapnilv/wp-agent-experience/actions/runs/48361586456), which published `wpai-cli@0.3.0` via OIDC with SLSA provenance
- [x] [GitHub Release v0.3.0](https://github.com/patilswapnilv/wp-agent-experience/releases/tag/v0.3.0) created from the `CHANGELOG.md` `0.3.0` section (notes the transitive `npm audit` advisories via `@wp-playground/cli@3.1.68`)

## `0.2.2` Checkpoint Checklist (Historical — never published; superseded by `0.3.0`)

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
