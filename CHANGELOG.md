# Changelog

All notable changes to `wpai-cli` and this repository are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/) (while below `1.0.0`, minor bumps may contain breaking changes).

## [Unreleased]

### Fixed in the next patch

- Explicit `npx wpai-cli@latest` first-run commands, actionable Node version guard, and pinned npx commands in scaffold output, README and npm scripts so global `wpai` is not required.

### Research site

- **Data-first research site at `wpai.swapnilpatil.in`.** The home page answers three questions, each with one number and its 95% interval: do agents choose WordPress unprompted (Andy Peatling's October 2026 baseline), does neutral fit guidance change the choice (63 controlled trials), and do agents consider it on the open web (33 December runs). New pages for each question, the prompts used, every run (filterable), and the roadmap with upstream status.
- **One source of truth for numbers.** `scripts/build_metrics.py` computes `site/data/metrics.json` (Wilson intervals, one-sided Fisher tests) from `benchmarks/results/`; Pages CI fails if it, `docs/assets/findings.svg` or `docs/assets/results-chart.svg` drift from the data. `scripts/upstream_baseline.py` stores only aggregate counts from the pinned upstream run file and can recheck them.
- `benchmarks/results/claude-openai-discovery-comparison-2026-12-20/summary.json`: machine-readable transcription of the Claude, comparison-card and explicit-event tables (no new runs).
- **Visual language shared with swapnilpatil.in:** Instrument Serif, Geist and Geist Mono (self-hosted, SIL OFL 1.1), burnt-orange accent, light and dark themes with a toggle. Docs pages use the same header and footer.
- README hero is now the findings card (`docs/assets/findings.svg`); the results chart uses the new palette.

### Documentation

- Credit Andy Peatling’s original WordPress Agent Benchmarks and WordCamp Canada talk across the project README, research landing page, and npm README. Clarify the 193 builds / 197 completed suitable-run denominators and distinguish the independent WPAI studies from the upstream baseline.

## [0.3.1] — 2026-12-09

### Added

- **`wpai install-skill` one-command skill installer** (`--agent <agents|claude|cursor|codex|antigravity|opencode|all>`, `--global`, `--dir`, `--dest`, `--force`, `--dry-run`, `--json`): installs `skills/wp-platform-selection/` together with `registry/wp-capabilities.json` bundled inside `references/` so coding agents and `evaluate-fit.mjs` work out of the box without cloning this repository.
- **README visual assets & reproducible generators:** replaced the hero quickstart GIF placeholder (`docs/assets/quickstart.gif`, recorded from live WordPress Playground WASM execution via `scripts/generate-quickstart-gif.py`) and the 63-run results chart placeholder (`docs/assets/results-chart.svg`, generated from `benchmarks/results/summary*.json` via `scripts/generate-results-chart.py` with CI `--check` drift verification).

## [0.3.0] — 2026-12-09

Promoted to `main` in [PR #38](https://github.com/patilswapnilv/wp-agent-experience/pull/38) (`4fad689`); tagged `v0.3.0` and published to npm on 2026-12-09 as the first npm release since `0.2.1`. It includes everything tagged as `v0.2.2` (that tag never reached npm because the publish workflow could not authenticate), plus the changes below.

### Breaking

- **Node.js `>= 24.18.0` is now required** (was `>= 22.0.0`). The floor is set by `@php-wasm/*@3.1.68`, which `@wp-playground/cli@3.1.68` depends on.
- **All six presets were rewritten as block (FSE) themes.** `wpai init` now scaffolds a local block theme and mu-plugin under `wp-content/`, plus `content.wxr` imported by the Blueprint. Projects scaffolded by earlier versions are unaffected, but re-running `init` produces a different layout.
- **`wpai validate-registry` is stricter.** Every non-null `blueprint_preset` in the capability registry must name a known preset (schema `enum` plus a semantic check). Custom registries with other values now fail validation.
- **`wpai export --json` prints compact JSON** instead of pretty-printed JSON, to avoid stdout truncation on large materialized exports. Parse it as JSON rather than relying on line layout.

### Added

- `required_theme` check in `verify.json`, validated by the verify probe against the active theme stylesheet.
- `wpai init` writes `start` / `run-blueprint` scripts that mount local `wp-content/themes`, `plugins` and `mu-plugins`, so plain `@wp-playground/cli` sees the same site as `wpai verify`.
- `wpai export` translates bundled (local) block themes into `wp theme activate` commands instead of skipping them.
- `wpai export --dry-run` (and MCP `wpai_export` `dry_run: true`) runs full static or Playground materialization, PHP SHA-256 inventory, and secret-token scanning in a self-cleaning temp directory with zero writes to `--out` (`T7`).
- `wpai validate <dir>` (and MCP `wpai_validate`) accepts a project directory and resolves `<dir>/blueprint.json` automatically.
- Discovery skill and registry treat documentation portals as **contested** (trade-offs stated) rather than a hard reject, and map the `nonprofit`, `course` and `migration` presets.
- Preset mu-plugins register Abilities API entries with MCP-visibility metadata for use with `WordPress/mcp-adapter`.
- WordPress Coding Standards (PHPCS) gate for bundled PHP (`npm run lint:php`).
- CI runs build, validate and unit tests on macOS as well as Linux; `.nvmrc` is the single Node version source for CI and publish.
- Benchmark: declarative Harbor A–D condition spec, guardrail validator, and task builder (`benchmarks/wpab-integration/`).

### Changed

- `@wp-playground/cli` pinned to `3.1.68` (was `3.1.66`).
- `wpai export` and materialization exclude the temporary `wordpress-importer` plugin that Playground installs during WXR import; `setup.sh` pins it separately.
- Repository-level `npm` overrides for `ws` (`^8.23.1`) and `qs` (`^6.17.1`) clear `npm audit` for installs of this repository. They do not apply when `wpai-cli` is installed from npm, so dependent projects still resolve `ws@8.21.0` through `@wp-playground/cli@3.1.68` until upstream updates it.
- README rewritten for first-time users; internal process files moved to `docs/internal/`.

### Fixed

- `wpai init --name` now validates `--name` against XML 1.0 character ranges before writing files, applies the name to the preset's `content.wxr` (markup-escaped, with `$` replacement patterns inserted literally), and updates commerce's alternate `blueprint.woocommerce.json` with `--name`, `--wp` and `--php`. Previously every preset's WXR kept its default name, so the scaffolded `small-business` homepage said "Welcome to Hearthstone Bakery" even with `--name "Sunrise Bakery"`, and the commerce and publishing headings showed the same mismatch.
- `evaluate-fit.mjs` automatically resolves `references/wp-capabilities.json` when installed inside `.agents/skills/wp-platform-selection/` and uses `fs.realpathSync` in its CLI entrypoint check for symlinked working paths (such as macOS `/var` → `/private/var`).
- Harbor `setup-wpai-env.sh` keeps `/app` free of `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` context hints under Condition D (unprompted discovery).
- Publishing preset: imported posts are reassigned to their intended authors after WXR import.
- FSE preset READMEs: correct Playground `--mount` commands.

## [0.2.2] — 2026-11-28 (tagged; not published to npm)

### Added

- Stage 2 materialized export: `content.wxr` + `wpai-state.json` + `MANIFEST.sha256`, with no raw `runPHP` replay.
- Gate 3 production parity CI on MariaDB + WordPress (`npm run test:parity`).
- Registry and skill assets bundled in the npm tarball; `npm run test:pack` smoke-tests the packed tarball outside the repo.
- Tag-triggered npm publish workflow (Trusted Publishing or `NPM_TOKEN`).
- `CONTRIBUTING`, `SECURITY`, `CODE_OF_CONDUCT`, issue and PR templates.

### Security

- Export hardening for threats T1, T3, T4, T5, T7, and closed `process.cwd()` asset shadowing (T6). See [`docs/export-security-and-parity.md`](./docs/export-security-and-parity.md).

### Changed

- Untranslatable Blueprint steps are reported and export fails safe by default.

## [0.2.1] — 2026-11-26

- npm package renamed to `wpai-cli` (binaries `wpai-cli` and `wpai`); package README and keywords added.

## 0.2.0 — 2026-11-26 (npm only; no git tag)

- `wpai mcp` stdio MCP server, `wpai export` production bridge, and three more verified presets (`nonprofit`, `course`, `migration`).
- 27 held-out benchmark trials, including unprompted discovery (Condition D).

## [0.1.0-rc.1] — 2026-11-26

- Initial research release: discovery skill, capability registry, `wpai` CLI wrapping `@wp-playground/cli`, three presets, and the 36-run main study.

[Unreleased]: https://github.com/patilswapnilv/wp-agent-experience/compare/v0.3.1...HEAD
[0.3.1]: https://github.com/patilswapnilv/wp-agent-experience/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/patilswapnilv/wp-agent-experience/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/patilswapnilv/wp-agent-experience/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/patilswapnilv/wp-agent-experience/releases/tag/v0.2.1
[0.1.0-rc.1]: https://github.com/patilswapnilv/wp-agent-experience/releases/tag/v0.1.0-rc.1
