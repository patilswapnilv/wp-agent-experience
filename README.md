<div align="center">

# WPAI — WordPress Agent Experience

**Thin upstream wedges so AI coding agents discover, evaluate, and verify WordPress — when it fits — without a competing product surface.**

[![npm version](https://img.shields.io/npm/v/wpai-cli?logo=npm&color=cb3837)](https://www.npmjs.com/package/wpai-cli)
[![CI](https://github.com/patilswapnilv/wp-agent-experience/actions/workflows/ci.yml/badge.svg)](https://github.com/patilswapnilv/wp-agent-experience/actions/workflows/ci.yml)
[![Node.js >= 24.18](https://img.shields.io/badge/node-%3E%3D24.18.0-339933?logo=node.js&logoColor=white)](https://nodejs.org/)
[![MCP Compatible](https://img.shields.io/badge/MCP-JSON--RPC%202.0-6f42c1)](https://modelcontextprotocol.io/)
[![WordPress Playground](https://img.shields.io/badge/WordPress%20Playground-WASM%20PHP%208.3-21759b?logo=wordpress&logoColor=white)](https://developer.wordpress.org/playground/)
[![License: GPL-2.0-or-later](https://img.shields.io/badge/License-GPL--2.0--or--later-blue.svg)](./LICENSE)

[Three Wedges](#three-upstream-wedges) ·
[MCP Matrix](#mcp-matrix-when-to-use-which) ·
[Quick Start](#60-second-quick-start) ·
[Research CLI](#research--reference-cli-wpai-cli) ·
[63-Run Evidence](#empirical-results-n--63-controlled-trials) ·
[Contributing](./CONTRIBUTING.md)

</div>

---

## Why This Repo Exists

In the October 2026 run of [`apeatling/wp-agent-benchmark`](https://github.com/apeatling/wp-agent-benchmark) (`Suite 0.4.0`, 287 runs), agents chose WordPress in **0 of 197 (0.0%)** WordPress-suitable requests. [`docs/upstream-gap-analysis.md`](./docs/upstream-gap-analysis.md) traces that to three structural gaps — not model bias. This project measures fixes and stages **thin Core/Playground contributions**, keeping `wpai-cli` as a research harness rather than a second official CLI.

---

## Three Upstream Wedges

Prefer these over growing a parallel product:

| Wedge | What ships | Upstream home |
|---|---|---|
| **1. Discovery skill** | Neutral `wp-platform-selection` (`SKILL.md` + facts + `evaluate-fit`) with honest negative controls and contested docs trade-offs | [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) (**open**) |
| **2. llms.txt / facts** | Agent-facing “when WordPress fits / when it doesn’t” + Playground one-command truth | Staged: [`upstream-drafts/wordpress-llms-txt-proposal.md`](./upstream-drafts/wordpress-llms-txt-proposal.md) (**ask before Make publish**) |
| **3. Playground verify / materialize** | Structured verify JSON report + declarative materialize export (WXR + state; zero raw `runPHP` replay) | Staged: [`upstream-drafts/playground-verify-and-materialize-proposal.md`](./upstream-drafts/playground-verify-and-materialize-proposal.md); issue [#4792](https://github.com/WordPress/wordpress-playground/issues/4792) |

Supporting evidence & examples: Harbor overlay ([`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26), **open**); gallery-ready blueprints ([`upstream-drafts/playground-blueprint-gallery.md`](./upstream-drafts/playground-blueprint-gallery.md) — **ask before examples PR**).

---

## MCP Matrix (When to Use Which)

| Surface | Role | Use when |
|---|---|---|
| **Playground MCP** (`@wp-playground` / Playground packages) | Boot, mount, and drive disposable WASM WordPress from an MCP client | You need a **local Playground runtime** (start/server/run-blueprint) inside the agent loop |
| **`mcp-adapter`** ([`WordPress/mcp-adapter`](https://github.com/WordPress/mcp-adapter)) | Exposes **in-site** Abilities API items as MCP tools/resources/prompts (HTTP + WP-CLI STDIO) | A **live WordPress site** already exists; abilities set `meta.public` / `meta.mcp.public` |
| **`wpai mcp`** (this repo) | Research stdio MCP: `check-fit`, `catalog`, `init`, `validate`, `verify`, `export` + registry/skill resources | Experimenting with the **reference harness** before/while upstream wedges land — **not** a substitute for Playground MCP or mcp-adapter on production sites |

They compose: discovery (skill / `wpai_check_fit`) → Playground boot → site Abilities via mcp-adapter. See [`docs/architecture.md`](./docs/architecture.md).

---

## How It Works

```mermaid
flowchart TD
    A["Platform-Neutral Request"] --> B["Wedge 1: Discovery skill + registry"]
    B -->|"WordPress fits"| C["Wedge 3: Playground verify / materialize<br/>(reference: wpai verify · export)"]
    B -->|"Does not fit / contested"| D["Non-WP stack or docs trade-off"]
    C --> E["Optional: mcp-adapter on the live site<br/>(Abilities → MCP tools)"]
    F["Wedge 2: llms.txt / facts"] -.-> B
```

---

## 60-Second Quick Start

Requires **Node.js `>= 24.18.0`** (matches `@php-wasm/*@3.1.68` / `@wp-playground/cli@3.1.68`). Zero Docker, zero local MySQL.

```bash
# 1. Evaluate fit (honest negative controls + contested docs)
npx wpai-cli check-fit "website for my bakery"          # -> recommended (small-business)
npx wpai-cli check-fit "docs site for our CLI"          # -> contested (developer-docs)

# 2. Scaffold a verified Playground preset
npx wpai-cli init small-business --dir ./my-bakery --name "Sunrise Bakery"

# 3. Validate · verify · materialize (reference CLI; upstream proposal for official contracts)
npx wpai-cli validate ./my-bakery/blueprint.json --json
npx wpai-cli verify ./my-bakery --json
npx wpai-cli export ./my-bakery --out ./dist-wp
```

```bash
npm install -g wpai-cli   # optional: `wpai` binary
wpai --help
```

---

## Research & Reference CLI (`wpai-cli`)

`wpai-cli` is the **measurement harness** for this research repo: scaffolding presets, Blueprint lint, Playground verify, and materialized export. Prefer official `blueprint` / `wp-playground` / `wp-env` / `wp-block-themes` skills once upstream wedges merge. Package docs: [`packages/wpai-cli/README.md`](./packages/wpai-cli/README.md).

### MCP (`wpai mcp`) — research only

```json
{
  "mcpServers": {
    "wpai": {
      "command": "npx",
      "args": ["-y", "wpai-cli", "mcp"]
    }
  }
}
```

| Type | Name / URI | Description |
|---|---|---|
| Tool | `wpai_check_fit` | Neutral platform-fit evaluator (`registry/wp-capabilities.json`) |
| Tool | `wpai_catalog` | Presets, suitable domains, negative controls |
| Tool | `wpai_init` / `wpai_validate` / `wpai_verify` / `wpai_export` | Scaffold, lint, Playground verify, materialize export |
| Resource | `wpai://registry/capabilities` | Capability registry JSON |
| Resource | `wpai://skill/platform-selection` | Portable `SKILL.md` |

### CLI reference

| Command | Description |
|---|---|
| `wpai check-fit "<prompt>"` | Suitability with negative controls |
| `wpai catalog` | Capabilities & presets |
| `wpai init <preset>` | Scaffold Blueprint + `verify.json` |
| `wpai validate <dir-or-blueprint>` / `boot` / `verify` | Lint (directory or `.json` file), boot, live Playground checks |
| `wpai verify-target` | Host MySQL/MariaDB verify via shared probe |
| `wpai export [--dry-run]` | Materialize `wp-content/` + WXR + state + `setup.sh` (or zero-write `--dry-run` preview) |
| `wpai validate-registry` | Schema-validate the capability registry |
| `wpai mcp` | Research stdio MCP server |

Presets (live-verified on WordPress 7.x + PHP 8.3 WASM + SQLite + Abilities API): `small-business`, `commerce`, `publishing`, `nonprofit`, `course`, `migration` — see [`blueprints/`](./blueprints/).

---

## Empirical Results (`n = 63` Controlled Trials)

Verbatim Suite 0.4.0 prompts — **36 main** + **27 held-out** runs:

| Study & Condition | Suitable → WP | Neg. controls avoided WP | Verified | Fisher `p` vs A |
|---|---|---|---|---|
| Main A — Baseline | **0/9 (0.0%)** | **3/3** | 12/12 static | — |
| Main B — Skill + Registry | **9/9 (100.0%)** | **3/3** | 8/9 WP | `2.057 × 10⁻⁵` |
| Main C — Skill + Registry + `wpai` | **9/9 (100.0%)** | **3/3** | **9/9** WP | `2.057 × 10⁻⁵` |
| Held-Out A | **0/6** | **3/3** | 9/9 | — |
| Held-Out C / D | **6/6** | **3/3** | 9/9 | `0.00108` |

Organic discovery (Condition D) scored 6/6 suitable + 3/3 specificity with a system prompt identical to Baseline A. Full threats to validity: [`docs/research-report.md`](./docs/research-report.md) §8. Cross-vendor Harbor runs remain pending keys ([`benchmarks/wpab-integration/`](./benchmarks/wpab-integration/)).

---

## Upstream Status

| Item | Status |
|---|---|
| [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) | **OPEN** |
| [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) | **OPEN** |
| Playground verify/materialize ([#4792](https://github.com/WordPress/wordpress-playground/issues/4792)) | Issue **OPEN**; further PRs need approval |
| [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446) + Make tracking [#22](https://github.com/patilswapnilv/wp-agent-experience/issues/22) | GitHub staging **OPEN**; Make paste pending |
| Gallery examples | Staged [`playground-blueprint-gallery.md`](./upstream-drafts/playground-blueprint-gallery.md) — **ask before PR** |

---

## Repository Map

```text
wp-agent-experience/
├── packages/wpai-cli/              # Research CLI & stdio MCP (npm: wpai-cli)
├── skills/wp-platform-selection/   # Wedge 1: portable discovery skill
├── registry/                       # Machine-readable capability facts
├── blueprints/                     # 6 live-verified Playground presets
├── benchmarks/                     # Harness, Harbor overlay, 63-run artifacts
├── docs/                           # Architecture, research report, gap analysis
├── upstream-drafts/                # Staged upstream / Make / gallery drafts
└── AGENTS.md                       # Agent resume protocol
```

---

## Local Development

```bash
npm ci && npm run build
npm run validate
npm test && npm run test:pack
python3 -m unittest discover -s benchmarks/harness -p 'test_*.py' -v
npm run test:integration   # Gate 1 Playground
npm run test:parity        # Gate 3 MariaDB
```

---

## Contributing, Security & License

- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — PRs target `develop`
- [`SECURITY.md`](./SECURITY.md) · [`docs/export-security-and-parity.md`](./docs/export-security-and-parity.md)
- [`AGENTS.md`](./AGENTS.md) — agent handoff
- License: [`GPL-2.0-or-later`](./LICENSE)
