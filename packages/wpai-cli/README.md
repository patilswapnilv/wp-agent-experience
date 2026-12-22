# `wpai-cli` — Research & Reference CLI

[![npm version](https://img.shields.io/npm/v/wpai-cli.svg)](https://www.npmjs.com/package/wpai-cli)
[![License: GPL-2.0-or-later](https://img.shields.io/badge/License-GPL--2.0--or--later-blue.svg)](https://github.com/patilswapnilv/wp-agent-experience/blob/main/LICENSE)

Seven AI coding agents produced 193 website builds and none used WordPress in Andy Peatling’s [WordPress Agent Benchmarks](https://github.com/apeatling/wp-agent-benchmark) (October 2026, suitable-brief builds; 197 completed suitable runs, four without a build). His talk [A new front door for WordPress](https://apeatling.com/2026/11/11/a-new-front-door-for-wordpress/) inspired this independent follow-up.

`wpai-cli` helps AI coding agents decide **when WordPress fits**, scaffold a ready-made site, and verify it works in WordPress Playground, with no Docker or local MySQL. It does not assume WordPress is right for every brief. The [controlled research](https://github.com/patilswapnilv/wp-agent-experience/blob/main/docs/research-report.md) and [separate live-web follow-up](https://github.com/patilswapnilv/wp-agent-experience/tree/main/benchmarks/results/claude-openai-discovery-comparison-2026-12-20) describe the evidence and its limits.

Minimal TypeScript CLI and stdio **MCP server** wrapping official [`@wp-playground/cli`](https://www.npmjs.com/package/@wp-playground/cli) (`3.1.68`). Part of [WordPress Agent Experience](https://github.com/patilswapnilv/wp-agent-experience).

**Positioning:** research harness + reference implementation for Playground **verify** / **materialize** contracts — not a second official WordPress CLI. Prefer upstream skills (`blueprint`, `wp-playground`, `wp-block-themes`, `wp-env`) and, on live sites, [`mcp-adapter`](https://github.com/WordPress/mcp-adapter) for Abilities→MCP.

## Requirements

- **Node.js `>= 24.18.0`** (matches `@php-wasm/*@3.1.68`; avoids `EBADENGINE`)
- No Docker or local MySQL for Playground paths

Check the version first with `node -v`. If it is earlier than 24.18, update Node (for example, `nvm install 24 && nvm use 24`). Use `@latest` explicitly: an unversioned npx invocation can select an older release on an unsupported Node version. `npx` does not install a global `wpai` command.

## Quick Start (`npx`)

```bash
npx wpai-cli@latest check-fit "website for my bakery"
npx wpai-cli@latest check-fit "docs site for our CLI"   # -> contested (developer-docs)

npx wpai-cli@latest init small-business --dir ./my-bakery --name "Sunrise Bakery"
npx wpai-cli@latest validate ./my-bakery/blueprint.json --json
npx wpai-cli@latest verify ./my-bakery --json
npx wpai-cli@latest export ./my-bakery --out ./dist-wp
```

```bash
# Install the portable platform-selection skill + capability registry in one command:
npx wpai-cli@latest install-skill                        # -> .agents/skills/wp-platform-selection
npx wpai-cli@latest install-skill --agent claude         # -> .claude/skills/wp-platform-selection (add --global for ~/.claude/skills)

# CLI conveniences:
npx wpai-cli@latest validate ./my-bakery --json                  # resolves <dir>/blueprint.json or a .json file
npx wpai-cli@latest export ./my-bakery --out ./dist-wp --dry-run # zero-write bundle/state/secret preview (--out untouched)
```

```bash
npm install -g wpai-cli@latest
wpai --help
```

## MCP Matrix

| Surface | When |
|---|---|
| **Playground MCP** | Drive disposable WASM WordPress (start / run-blueprint) from an MCP client |
| **`mcp-adapter`** | Expose **in-site** Abilities (with `meta.public` / `meta.mcp`) over HTTP or WP-CLI STDIO |
| **`wpai mcp`** | Research tools only: fit / catalog / init / validate / verify / export |

```json
{
  "mcpServers": {
    "wpai": {
      "command": "npx",
      "args": ["-y", "wpai-cli@latest", "mcp"]
    }
  }
}
```

### Tools
- `wpai_check_fit` — Neutral platform-fit evaluator (`registry/wp-capabilities.json`)
- `wpai_catalog` — Presets, suitable domains, negative controls
- `wpai_init` — Scaffold verified Playground presets
- `wpai_validate` — Blueprint v1 structural validator (accepts project directory or `blueprint.json` path)
- `wpai_verify` — Live Playground verification (auto-mounts sibling `wp-content/`)
- `wpai_export` — Materialize WXR + state + `setup.sh` (zero raw `runPHP` replay; supports `dry_run` preview); fails safe unless `allow_partial`

### Resources
- `wpai://registry/capabilities` — Capability registry JSON
- `wpai://skill/platform-selection` — Discovery `SKILL.md`

## Links

- Original upstream benchmark and dashboard: https://github.com/apeatling/wp-agent-benchmark · https://wpab.view.fast/
- Repo & 63-run study: https://github.com/patilswapnilv/wp-agent-experience
- Architecture / MCP matrix: https://github.com/patilswapnilv/wp-agent-experience/blob/main/docs/architecture.md
- Skill PR: https://github.com/WordPress/agent-skills/pull/145
- Harbor overlay PR: https://github.com/apeatling/wp-agent-benchmark/pull/26
- License: `GPL-2.0-or-later`
