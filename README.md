<div align="center">

# WPAI — WordPress Agent Experience

**Seven AI coding agents. 193 completed website builds. Zero WordPress builds. WPAI picks up the question raised by Andy Peatling’s [WordPress Agent Benchmarks](https://github.com/apeatling/wp-agent-benchmark): can agents make a better platform decision before they start building?**

[![npm version](https://img.shields.io/npm/v/wpai-cli?logo=npm&color=cb3837)](https://www.npmjs.com/package/wpai-cli)
[![CI](https://github.com/patilswapnilv/wp-agent-experience/actions/workflows/ci.yml/badge.svg)](https://github.com/patilswapnilv/wp-agent-experience/actions/workflows/ci.yml)
[![Node.js >= 24.18](https://img.shields.io/badge/node-%3E%3D24.18.0-339933?logo=node.js&logoColor=white)](https://nodejs.org/)
[![MCP Compatible](https://img.shields.io/badge/MCP-JSON--RPC%202.0-6f42c1)](https://modelcontextprotocol.io/)
[![WordPress Playground](https://img.shields.io/badge/WordPress%20Playground-WASM%20PHP%208.3-21759b?logo=wordpress&logoColor=white)](https://developer.wordpress.org/playground/)
[![License: GPL-2.0-or-later](https://img.shields.io/badge/License-GPL--2.0--or--later-blue.svg)](./LICENSE)

**[Research site: data, prompts and every run →](https://wpai.swapnilpatil.in)**

[Quickstart](#quickstart) ·
[Why](#why-this-exists) ·
[Results](#results) ·
[Use it with your agent](#use-it-with-your-agent) ·
[CLI reference](#cli-reference) ·
[Limitations](#limitations) ·
[Contributing](./CONTRIBUTING.md) ·
[Project write-up](https://swapnilpatil.in/open-source/wp-agent-experience)

</div>

<p align="center">
  <a href="https://wpai.swapnilpatil.in"><img src="./docs/assets/findings.svg" alt="0% of 193 agent-built sites from WordPress-suited briefs used WordPress; neutral fit guidance moved suitable briefs from 0% to 100%; 11 of 11 models shortlisted WordPress on the open web and 0 ranked it first. Each dot is one build." width="840" /></a>
</p>

---

Inspired by [A new front door for WordPress](https://apeatling.com/2026/11/11/a-new-front-door-for-wordpress/), WPAI is an independent, open-source experiment in making WordPress easier to assess, prototype and verify **when it fits**. It is not an official WordPress tool or an attempt to force WordPress into every project.

## What you get

- **A portable agent skill** ([`skills/wp-platform-selection/`](./skills/wp-platform-selection/)) — a `SKILL.md` your coding agent reads to decide, neutrally, whether WordPress fits a request. It says *no* to custom web apps and single static pages, and flags documentation sites as a genuine trade-off.
- **`wpai-cli`** ([npm](https://www.npmjs.com/package/wpai-cli)) — scaffolds a ready-made WordPress site, boots it in [WordPress Playground](https://developer.wordpress.org/playground/) (WebAssembly PHP + SQLite, so no Docker or MySQL), and runs live checks that return pass/fail JSON. It also runs as an MCP server.
- **Six verified starter sites** ([`blueprints/`](./blueprints/)) — small business, online store, publishing, nonprofit, online course, and migration, each with a block theme and a `verify.json` contract.

## Quickstart

Requires **Node.js 24.18 or later** and `wpai-cli` **0.3.1 or later**. No global CLI install is required.

Check the version first with `node -v`. If it is earlier than 24.18, update Node (for example, `nvm install 24 && nvm use 24`). Use `@latest` explicitly: an unversioned npx invocation can select an older release on an unsupported Node version. `npx` does not install a global `wpai` command.

<p align="center">
  <img src="./docs/assets/quickstart.gif" alt="wpai quickstart demo: check-fit, init, verify in WordPress Playground, and contested docs restraint" width="840" />
</p>

```bash
# 1. Ask whether WordPress fits the request
npx wpai-cli@latest check-fit "website for my bakery"
# -> Decision: recommended … Recommended preset: small-business

# 2. Scaffold a ready-made site
npx wpai-cli@latest init small-business --dir ./my-bakery --name "Sunrise Bakery"

# 3. Boot it in WordPress Playground and run live checks
npx wpai-cli@latest verify ./my-bakery
# -> VERIFY PASS … [PASS] required_theme … [PASS] rest_api_types_200 … [PASS] no_php_errors
```

To browse the site, run `npm start` inside `./my-bakery` and open <http://127.0.0.1:9400>. Add `--json` to any command for machine-readable output.

The skill is not WordPress-at-all-costs. Try a request it should push back on:

```bash
npx wpai-cli@latest check-fit "docs site for our CLI"   # -> contested: lists Starlight, VitePress, Docusaurus, MkDocs
```

## Why this exists

At WordCamp Canada, Andy Peatling presented [A new front door for WordPress](https://apeatling.com/2026/11/11/a-new-front-door-for-wordpress/). In the October 2026 snapshot of his open [WordPress Agent Benchmarks](https://github.com/apeatling/wp-agent-benchmark), seven coding-agent/model pairings received platform-neutral requests. Of the 197 completed runs on briefs classified by the benchmark as WordPress-suitable, 193 produced builds and none used WordPress; four did not produce a build. There were 90 additional completed negative-control runs. See the [pinned Suite 0.4.0 run records](https://github.com/apeatling/wp-agent-benchmark/blob/0310c2f11d12c3ce853a92a90458c9e229a26ab3/data/choose/runs/2026-10.jsonl) and [benchmark dashboard](https://wpab.view.fast/).

The experiment raises a practical question for the open web: who gets to edit, maintain and own the site after the agent leaves? Andy's recommendations to improve selection, setup and handoff motivated this follow-up. Upkeep, perceived complexity and security were among the reported reasons for not choosing WordPress. These are observations and hypotheses, not proof of a single cause.

[Our upstream gap analysis](./docs/upstream-gap-analysis.md) and controlled experiments test whether neutral fit guidance, accurate capability facts and a local verification workflow change the outcome without making agents pick WordPress where it doesn't belong.

## Results

63 controlled trials using the benchmark's verbatim prompts: a 36-run main study and a 27-run held-out study on prompts not used during development. Each arm included negative controls (requests where WordPress is the wrong choice).

| Condition | Chose WordPress on suitable requests | Avoided WordPress on negative controls | Outputs verified working |
|---|---|---|---|
| Baseline: no skill (main + held-out) | **0 / 15** | 6 / 6 | 21 / 21 |
| Skill + registry (main) | **9 / 9** | 3 / 3 | 11 / 12 (8 / 9 WordPress) |
| Skill + registry + `wpai` CLI (main + held-out) | **15 / 15** | 6 / 6 | 21 / 21 |
| Skill installed, never mentioned in the prompt (held-out) | **6 / 6** | 3 / 3 | 9 / 9 |

In short: WordPress selection on suitable requests went from 0% to 100% with the skill, and no negative control was pushed to WordPress. Fisher's exact test against baseline (one-sided): `p = 2.06 × 10⁻⁵` (main study) and `p = 0.00108` (held-out). "Verified" means WordPress sites passed live Playground checks. Non-WordPress outputs received static artifact inspection in the main study (no build run) and output-appropriate checks in the held-out study (builds/tests for app and generator projects; syntax and asset checks for plain static outputs).

**Read these numbers with the caveats below.** All 63 runs used a single model family, and the harness was built by the same author who built the skill. Raw data: [`benchmarks/results/`](./benchmarks/results/). Full method and analysis: [`docs/research-report.md`](./docs/research-report.md).

<p align="center">
  <img src="./docs/assets/results-chart.svg" alt="Bar chart of 63 controlled trials: WordPress selection on suitable requests rose from 0/15 (0%) at baseline to 15/15 (100%) with skill + wpai CLI and 6/6 (100%) unprompted, with 100% negative-control avoidance across all conditions" width="840" />
</p>

[Reproduce the October platform-choice audit](https://wpai.swapnilpatil.in/choose/#method) · [Project site build and GitHub Pages setup](./site/README.md).

**Cross-model follow-up:** [Claude Code and OpenAI discovery comparison](./benchmarks/results/claude-openai-discovery-comparison-2026-12-20/README.md) includes nine Claude runs, with a separate [comparison-card experiment protocol](./benchmarks/results/claude-openai-discovery-comparison-2026-12-20/protocol.md).

**Separate live-web pilot (December 2026):** [OpenAI platform-discovery results](./benchmarks/results/openai-discovery-pilot-2026-12-20/README.md). All eight tested model variants shortlisted WordPress for a community site; none ranked it first. This exploratory pilot uses a different protocol and is not pooled with the controlled trials above.

## Limitations

These come from [`docs/research-report.md` §8](./docs/research-report.md#8-remaining-threats-to-validity-and-limitations) and apply to every number above:

1. **One model family.** All 63 trials ran on a single provider's models. Cross-vendor runs through the upstream benchmark's Docker harness ([`benchmarks/wpab-integration/`](./benchmarks/wpab-integration/)) are ready but have not been run (they need API keys).
2. **Author-built harness.** Detection and verification are deterministic (the detector is ported from the upstream benchmark), but the same agent system that built WPAI orchestrated the trials, and the exported records are schema-compatible with the upstream runner rather than produced by it.
3. **Small samples, one run per prompt.** No repeat-run variance estimate yet; confidence intervals are wide (for example 61–100% for 6/6).
4. **Local discovery only.** The "never mentioned" condition had the skill installed in the workspace; it does not show that agents find WordPress guidance on the open web.
5. **Local runtime, not production.** Playground uses SQLite. `wpai export` and a MariaDB parity check in CI help, but production hosting (backups, TLS, real payments) was not evaluated.
6. **Debatable cases.** Two course prompts have reasonable hosted-SaaS alternatives; the upstream classification was kept as-is.

## Use it with your agent

**Skill (one command).** Install [`skills/wp-platform-selection/`](./skills/wp-platform-selection/) (plus [`registry/wp-capabilities.json`](./registry/wp-capabilities.json) bundled inside `references/`) directly into your workspace or global agent config:

```bash
npx wpai-cli@latest install-skill                        # -> .agents/skills/wp-platform-selection (Codex, Antigravity, OpenCode)
npx wpai-cli@latest install-skill --agent claude         # -> .claude/skills/wp-platform-selection (Claude Code)
npx wpai-cli@latest install-skill --agent cursor         # -> .cursor/skills/wp-platform-selection (Cursor)
npx wpai-cli@latest install-skill --agent all            # -> .agents/, .claude/, and .cursor/ in one command
```

Add `--global` to install into your user-level skills folder (for example `~/.claude/skills/` or `~/.agents/skills/`), or `--force` to update an existing copy. That `.agents/skills/` setup matches the "never mentioned" condition above, where it was the only change from baseline. The skill is also proposed upstream as [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145).

**MCP server.** Add `wpai` to any MCP client:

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

| Type | Name / URI | Description |
|---|---|---|
| Tool | `wpai_check_fit` | Neutral platform-fit evaluation from [`registry/wp-capabilities.json`](./registry/wp-capabilities.json) |
| Tool | `wpai_catalog` | Presets, suitable domains, negative controls |
| Tool | `wpai_init` / `wpai_validate` / `wpai_verify` / `wpai_export` | Scaffold, lint, Playground verify, production export |
| Resource | `wpai://registry/capabilities` | Capability registry JSON |
| Resource | `wpai://skill/platform-selection` | Portable `SKILL.md` |

**Which MCP server when.** Use the **Playground MCP** to drive a disposable Playground runtime, [**`WordPress/mcp-adapter`**](https://github.com/WordPress/mcp-adapter) to expose a live site's Abilities as MCP tools, and **`wpai mcp`** for fit evaluation, scaffolding and verification while you prototype. They compose: decide → boot → operate the live site. See [`docs/architecture.md`](./docs/architecture.md).

```mermaid
flowchart TD
    A["Platform-neutral request"] --> B["Skill + capability registry"]
    B -->|"WordPress fits"| C["wpai init → verify → export<br/>(WordPress Playground)"]
    B -->|"Doesn't fit / trade-off"| D["Non-WordPress stack, or explain the trade-off"]
    C --> E["Optional: mcp-adapter on the live site"]
```

## CLI reference

Install globally for the shorter `wpai` command: `npm install -g wpai-cli@latest`. Package docs: [`packages/wpai-cli/README.md`](./packages/wpai-cli/README.md).

| Command | Description |
|---|---|
| `wpai install-skill` | Install `wp-platform-selection` + capability registry (`--agent claude\|cursor\|codex\|antigravity\|all`, `--global`, `--force`) |
| `wpai check-fit "<request>"` | Does WordPress fit? (`recommended`, `contested`, `not_recommended`, or asks for clarification) |
| `wpai catalog` | Capabilities and presets |
| `wpai init <preset>` | Scaffold a Blueprint, block theme, content and `verify.json` |
| `wpai validate <dir-or-blueprint>` / `boot` / `verify` | Lint the Blueprint (directory or `.json` file), boot it, run live Playground checks |
| `wpai verify-target` | Run the same checks against a MySQL/MariaDB WordPress |
| `wpai export [--dry-run]` | Materialize `wp-content/` + WXR + state + `setup.sh` for production (or zero-write `--dry-run` preview) |
| `wpai validate-registry` | Schema-validate the capability registry |
| `wpai mcp` | Start the stdio MCP server |

Presets: `small-business`, `commerce`, `publishing`, `nonprofit`, `course`, `migration`. Each is live-verified on WordPress 7.x, PHP 8.3 (WASM), SQLite and the Abilities API. See [`blueprints/`](./blueprints/).

## Project status & upstream

WPAI is a research project that aims to land its pieces in official WordPress projects rather than grow a separate product. `wpai-cli` is the reference implementation and measurement harness.

| Piece | Upstream home | Status |
|---|---|---|
| Discovery skill | [`WordPress/agent-skills#145`](https://github.com/WordPress/agent-skills/pull/145) | PR open |
| Benchmark overlay (cross-vendor runs) | [`apeatling/wp-agent-benchmark#26`](https://github.com/apeatling/wp-agent-benchmark/pull/26) | PR open |
| Playground verify / materialize | [`WordPress/wordpress-playground#4792`](https://github.com/WordPress/wordpress-playground/issues/4792) · [draft](./upstream-drafts/playground-verify-and-materialize-proposal.md) | Issue open |
| Agent-facing `llms.txt` facts | [`WordPress/ai#1446`](https://github.com/WordPress/ai/issues/1446) · [draft](./upstream-drafts/wordpress-llms-txt-proposal.md) | Discussion open |
| Gallery-ready blueprints | [draft](./upstream-drafts/playground-blueprint-gallery.md) | Staged, not submitted |

Release history: [`CHANGELOG.md`](./CHANGELOG.md).

## Repository map

```text
wp-agent-experience/
├── packages/wpai-cli/              # CLI + stdio MCP server (npm: wpai-cli)
├── skills/wp-platform-selection/   # Portable discovery skill
├── registry/                       # Machine-readable capability facts + JSON Schema
├── blueprints/                     # Six live-verified Playground presets
├── benchmarks/                     # Harness, upstream overlay, 63-run raw data
├── docs/                           # Architecture, research report, gap analysis
│   └── internal/                   # Project-management records (status, tasks, decisions)
└── upstream-drafts/                # Proposals staged for upstream projects
```

## Local development

```bash
npm ci && npm run build
npm run validate                   # registry + all blueprints
npm test && npm run test:pack      # unit tests + packed-tarball smoke test
python3 -m unittest discover -s benchmarks/harness -p 'test_*.py' -v
npm run test:integration           # live Playground verification of all presets
npm run test:parity                # export parity on MariaDB (needs Docker)
```

## Contributing, security & license

- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — pull requests target `develop`
- [`SECURITY.md`](./SECURITY.md) · [`docs/export-security-and-parity.md`](./docs/export-security-and-parity.md)
- [`AGENTS.md`](./AGENTS.md) — instructions for AI coding agents working on this repo
- License: [GPL-2.0-or-later](./LICENSE)
