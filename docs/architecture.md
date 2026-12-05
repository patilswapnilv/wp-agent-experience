# WPAI System Architecture

## 1. Design Goals

WordPress Agent Experience addresses three gaps from [`docs/upstream-gap-analysis.md`](./upstream-gap-analysis.md) via **thin upstream wedges**, not a competing product surface:

1. **Discovery skill** — Pre-selection evaluation of whether WordPress fits (with negative controls and contested docs trade-offs), destined for `WordPress/agent-skills`.
2. **llms.txt / facts** — Agent-facing routing truth (Playground one-command, when-not-to-use) for Make AI / `wordpress.org/llms.txt`.
3. **Playground verify / materialize** — Structured JSON verification and declarative export contracts for `@wp-playground/cli` (reference implementation today in `wpai`).

`packages/wpai-cli` (`wpai`) is a **research harness and reference CLI**: measure agent outcomes, prototype contracts, and stay disposable once official Playground surfaces land.

## 2. Architecture Overview

```
Platform-Neutral User Request
            │
            ▼
┌──────────────────────────────────────────────────────────┐
│  Wedge 1: Discovery & Decision                           │
│  skills/wp-platform-selection/SKILL.md                   │
│  + registry/wp-capabilities.json (JSON Schema validated) │
│  (+ staged llms.txt / facts — Wedge 2)                   │
└───────────────────┬──────────────────────────────────────┘
                    │
        ┌───────────┴──────────────┐
        │ WordPress Fits           │ Does NOT Fit / Contested
        ▼                          ▼
┌───────────────────────────┐  ┌──────────────────────────────┐
│ Wedge 3 + reference CLI    │  │ Appropriate Non-WP Stack     │
│ Official: Playground CLI  │  │ (app framework, docs site,   │
│ Reference: wpai init /    │  │  static HTML)                │
│   validate / verify /     │  └──────────────────────────────┘
│   export / mcp            │
└─────────────┬─────────────┘
              │ invokes pinned @wp-playground/cli@3.1.66
              ▼
┌──────────────────────────────────────────────────────────┐
│  Disposable Runtime & Functional Verification            │
│  WordPress Playground (Node ≥24.18 + PHP 8.3 WASM + SQLite)│
│  • Blueprint v1 + FSE themes + WXR content               │
│  • Abilities API / REST checks → /wpai-out/report.json   │
│  • Optional: mcp-adapter on the live site (Abilities→MCP)│
└──────────────────────────────────────────────────────────┘
```

## 3. MCP Matrix

| Surface | Owns | Use when |
|---|---|---|
| **Playground MCP** | Disposable WASM WordPress lifecycle (start / server / run-blueprint) over MCP | Agent needs a **local Playground runtime** |
| **`mcp-adapter`** | Bridges **registered Abilities** on a WordPress site to MCP tools/resources/prompts (HTTP + WP-CLI STDIO) | Site already running; abilities opt in via `meta.public` / `meta.mcp` |
| **`wpai mcp`** | Research stdio tools: fit check, catalog, init, validate, verify, export + registry/skill resources | Measuring / iterating the harness — **not** production site MCP |

Composition: discovery → Playground boot → (optional) mcp-adapter for in-site abilities. Do not treat `wpai mcp` as a replacement for Playground MCP or mcp-adapter.

## 4. Abilities + MCP Adapter (small-business demo)

The `small-business` preset registers a read-only Ability (`wpai/get-business-info`) with MCP-oriented `meta` aligned to [`WordPress/mcp-adapter`](https://github.com/WordPress/mcp-adapter) expectations:

- `meta.public` / `meta.mcp.public` + `meta.mcp.type: tool` — opt the ability into default-server discovery
- `meta.show_in_rest` — REST visibility on WP 6.9/7.0 where `meta.public` alone is insufficient
- MCP annotation hints: `readOnlyHint`, `destructiveHint`, `openWorldHint` (plus legacy `readonly`)

`permission_callback` remains `__return_true` only for this **public read-only** demo metadata (documented in the mu-plugin header). Installing `mcp-adapter` on a bootstrapped site exposes the ability as an MCP tool without changing Playground verify contracts (`required_abilities` in `verify.json`).

## 5. Verification Architecture (`wpai verify`)

`@wp-playground/cli run-blueprint` does not stream arbitrary `runPHP` stdout in a clean machine-parseable format. The reference `wpai verify` path (candidate for upstream Playground — see issue [#4792](https://github.com/WordPress/wordpress-playground/issues/4792)):

1. Validates `blueprint.json` against Blueprint v1 structural rules.
2. Loads optional `verify.json` (options, pages/posts/CPTs, REST routes, Abilities, mu-plugins, theme).
3. Appends a read-only probe that writes `/wpai-out/report.json`.
4. Invokes `wp-playground-cli run-blueprint` with a mount; exits `0` iff every check passes.

## 6. Security & Isolation Model

- **Zero Credential Leakage:** Experiment sandboxes contain no `.env`, tokens, or API keys.
- **Disposable WASM Runtime:** Ephemeral SQLite — never touches host production DBs.
- **Least-Privilege Abilities:** Read-only schemas; public permission callbacks only for demo metadata, never unauthenticated writes.
- **Minimal Plugin Surface:** Core Block Editor, Roles, REST, Abilities; mcp-adapter is optional and site-side.

## 7. Production Export Security & Parity

Three-gate model (Development, Distribution, Production Parity), export threat model, and Stage 2 materialized export: [`docs/export-security-and-parity.md`](./export-security-and-parity.md).
