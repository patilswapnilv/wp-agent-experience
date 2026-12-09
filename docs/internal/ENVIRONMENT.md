# ENVIRONMENT.md — Execution Environment & Toolchain

**Last Updated (UTC):** 2026-11-30  
**Purpose:** Verified toolchain constraints for agents continuing WPAI work. Historical remote-devbox notes retained; current CI and Playground pins are authoritative.

## 1. Node.js Engine (authoritative)

| Constraint | Value | Why |
|---|---|---|
| Project `engines.node` | **`>=24.18.0`** | Matches `@php-wasm/*@3.1.68` / `@wp-playground/cli@3.1.68` |
| GitHub Actions CI | **Node.js 24** (`.github/workflows/ci.yml`) | Same major as publish workflow; eliminates `EBADENGINE` |
| Local / agent hosts | Install Node **≥ 24.18.0** before `npm ci` / Playground verify | Do **not** rely on ignoring engine warnings |

Pinned Playground stack: `@wp-playground/cli@3.1.68` → `@php-wasm/node@3.1.68` declares `engines.node: ">=24.18.0"`.

## 2. Current Maintainer Host (spot-check)

| Resource | Typical value |
|---|---|
| OS | macOS / Linux x86_64 or arm64 |
| Node.js | `v24.x` (`>=24.18.0`) |
| npm | Bundled with Node 24 |
| Python | `3.12+` (harness unit tests) |
| Git + `gh` | Authenticated to `patilswapnilv/wp-agent-experience` |
| Docker | Optional for Gate 3 MariaDB parity / Harbor overlay builds |

## 3. Historical Remote Devbox Snapshot (2026-11-26)

Early mission work ran on a Google-managed Linux devbox with **Node `v22.23.5`**. That host triggered non-blocking `EBADENGINE` from `@php-wasm` while Playground still booted. **That workaround is retired:** engines and CI now require Node ≥24.18 so agents must upgrade rather than ignore warnings.

| Resource (historical) | Verified Value (2026-11-26) |
|---|---|
| CPU / RAM | 2 vCPUs, ~7.8 GiB |
| Node.js (then) | `v22.23.5` — **superseded by ≥24.18.0 requirement** |
| Python | `3.12.16` |
| PHP CLI | `8.3.6` |
| GitHub CLI | Authenticated as `patilswapnilv` |

## 4. Network & Upstream Access

| Check | Expectation |
|---|---|
| `https://registry.npmjs.org` | Required for `npm ci` / Playground packages |
| `https://developer.wordpress.org` / Playground downloads | Required for live `test:integration` |
| GitHub (`patilswapnilv/wp-agent-experience`, upstream forks) | Required for PR push |

## 5. Secrets & Credentials

- Never place GitHub tokens, `.env` secrets, or API keys inside experiment sandboxes, Docker layers, or benchmark artifacts.
- Harbor multi-vendor runs (P0-B) wait for sponsor-supplied keys; keep keys env-only.

## 6. Continuation

Follow [`AGENTS.md`](../../AGENTS.md) resume protocol: read `STATUS.md` / `TASKS.md` / `BLOCKERS.md`, branch from `develop`, open PRs targeting `develop`.
