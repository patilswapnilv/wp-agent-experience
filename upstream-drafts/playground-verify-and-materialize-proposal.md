# Draft Proposal — WordPress Playground CLI: Structured Verify + Materialize Export

**Target:** [`WordPress/wordpress-playground`](https://github.com/WordPress/wordpress-playground) (`@wp-playground/cli` / Blueprint runtime)  
**Status:** SUBMITTED as issue — [`WordPress/wordpress-playground#4792`](https://github.com/WordPress/wordpress-playground/issues/4792) (2026-11-30). Follow-up PR still needs separate sponsor approval after design agreement.  
**Reference implementation:** [`wpai-cli`](../packages/wpai-cli/) in this repository (`wpai verify`, `wpai export`) — a research harness, **not** a candidate second official CLI

---

## Approval gate

> **Do not open a Playground issue or PR until the sponsor explicitly approves this specific external action.**  
> This file is staged under `upstream-drafts/` for review only.

---

## Problem

`@wp-playground/cli` already gives agents a one-command, zero-MySQL path to boot Blueprints. Two adjacent contracts are still missing for reliable agent loops:

1. **Structured verify / JSON report** — `run-blueprint` executes steps, but agents lack a first-class, machine-parseable pass/fail report for site options, content presence, REST routes, Abilities, and PHP fatals. Today they scrape logs or invent ad-hoc `runPHP` probes.
2. **Materialize export** — Blueprints often use `runPHP` / `importWxr` during ephemeral Playground boots. Replaying raw PHP on production MySQL/MariaDB hosts is unsafe and non-idempotent. Agents need a **declarative** handoff (WXR + allowlisted state + changed `wp-content/`) with **zero raw `runPHP` replay**.

WPAI implemented both as thin wrappers around pinned `@wp-playground/cli` to measure agent outcomes. The durable fix belongs upstream in Playground so every agent and skill can share the same contracts without depending on `wpai`.

---

## Positioning: reference implementation, not a competing CLI

| Role | Owner |
|---|---|
| Official runtime & CLI | `@wp-playground/cli` / WordPress Playground |
| Optional research / experiment harness | `wpai` (this repo) — may wrap Playground until upstream lands |
| Agent skills / discovery | `WordPress/agent-skills` (e.g. platform-selection) |

Proposal intent: **extract two thin CLI surfaces** (or Blueprint step + report conventions) into Playground. After adoption, `wpai` should call the official commands and shrink, not grow a parallel product surface.

---

## Contract 1 — Structured verify / JSON report

### Suggested shape

```bash
npx @wp-playground/cli verify \
  --blueprint=./blueprint.json \
  --checks=./verify.json \
  --out=./report.json
# exit 0 iff all checks pass; report.json always written
```

### `verify.json` (agent-authored contract)

Declarative expectations only — no executable PHP from the agent:

- Site options (`blogname`, `show_on_front`, …)
- Published pages/posts by slug/title; CPT counts
- Categories / terms; minimum user counts (non-admin editorial roles)
- Required themes / plugins / mu-plugins
- REST route presence; Abilities API (`WP_Ability`) presence/count
- Optional live HTTP checks when a server URL is available

### Report (`report.json`)

Stable schema including at least:

- `ok` (boolean), `wordpress_version`, `php_version`
- Per-check `{ name, passed, detail }`
- Counts, REST/Abilities snapshots, `php_last_error` on failure

### Reference pattern (WPAI)

- Shared probe: `packages/wpai-cli/src/php/verify-probe.php`
- Playground path: `wpai verify` (append read-only probe step, mount report path, parse JSON)
- Host path: same probe via `wp eval-file` / `wpai verify-target` on MariaDB — proves the contract is environment-agnostic

Upstream can own the CLI flag + report schema; consumers keep authoring only `verify.json`.

---

## Contract 2 — Materialize export (WXR + declarative state)

### Suggested shape

```bash
npx @wp-playground/cli materialize \
  --blueprint=./blueprint.json \
  --out=./dist/
# Writes content.wxr + state.json + changed wp-content/; never emits runPHP source
```

### Invariants (non-negotiable)

1. **Zero raw `runPHP` replay** in the export artifact — execute PHP only inside disposable Playground; emit WXR + declarative state for production.
2. **No secrets** — never export admin accounts, password hashes, salts, or SQLite drop-ins.
3. **No symlink following** under `wp-content/`.
4. **Fail safe** on host-level untranslatable steps unless an explicit `--allow-partial` (or equivalent) is set; report skipped steps in the result JSON.

### Artifact sketch

| File | Purpose |
|---|---|
| `content.wxr` | Posts/pages/media metadata created or modified by the Blueprint |
| `state.json` (name TBD) | Allowlisted options, front/posts page **slugs**, non-admin users without passwords, attachment/`_thumbnail_id` manifest |
| `wp-content/**` | Theme/plugin/mu-plugin files changed vs a clean snapshot |
| `MANIFEST.sha256` / deploy notes | Integrity + human checklist (optional but valuable for agents) |

### Reference pattern (WPAI)

- Extractor: `packages/wpai-cli/src/php/materialize-extract.php`
- Orchestration: `wpai export` (`--mode auto|materialized|static`)
- Threat model: `docs/export-security-and-parity.md`

---

## Why these two wedges (adoption framing)

Together with platform-selection discovery and honest `llms.txt` / facts, these are the **runtime** half of a three-wedge Core path:

1. **Discovery** — when WordPress fits (agent skill)  
2. **Facts / routing** — machine-readable guidance (`llms.txt` + capability facts)  
3. **Runtime contracts** — verify + materialize in official Playground CLI  

`wpai` demonstrated the loop; Playground should own the durable CLI surface.

---

## Empirical context (honest scope)

- **Verified in-repo:** 63 controlled runs (36 main + 27 held-out) within a **single model family**; Condition C (`verify` in the loop) reached **15/15** suitable WordPress selections with live Playground verification and **100%** negative-control restraint. See `docs/research-report.md` and `benchmarks/results/`.
- **Not yet claimed:** Multi-vendor Harbor trials across Claude / GPT / Gemini / open-weight families — runbook ready under `benchmarks/wpab-integration/`; **no Harbor metrics until real runs complete** (blocked on keys + approval).

Do not cite fabricated cross-vendor numbers in any Playground issue body.

---

## Suggested upstream issue outline (for when approved)

**Title:** Add structured `verify` JSON reports and safe Blueprint `materialize` export to `@wp-playground/cli`

**Body bullets:**

- Problem: agents need machine-parseable verification and production-safe export without `runPHP` replay  
- Proposal: two thin CLI contracts (or equivalent Blueprint conventions) as sketched above  
- Reference: link this draft + WPAI probe/export PHP once approval allows public linking  
- Non-goal: adopting `wpai` as an official second CLI  
- Ask: schema bikeshed on report + state JSON; willingness to accept a minimal PR after design agreement  

---

## Checklist before any external action

- [x] Sponsor reviews this draft  
- [x] Sponsor approves opening a Playground **issue** → [#4792](https://github.com/WordPress/wordpress-playground/issues/4792)  
- [ ] Sponsor separately approves any later **PR**  
- [x] Issue text stays free of unpublished Harbor claims  
- [x] Frame `wpai` only as reference implementation  
