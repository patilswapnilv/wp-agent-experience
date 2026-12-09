# BLOCKERS.md — Active & Resolved Blockers

## Active Blockers

| ID | Severity | Description | Impact | Workaround / Mitigation | Escalation Needed? |
|---|---|---|---|---|---|
| BLK-001 | Low | Native cloud scheduling (`/schedule`, `/automation`, `crontab`) not available in remote devbox | Cannot schedule automatic background wakes if conversation pauses | Persisted full resume protocol in `AGENTS.md` + frequent git commits; sponsor can trigger `/goal` or send a message from mobile browser | No |
| BLK-002 | Medium | No third-party LLM API keys (`OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) configured in VM | Cannot run live cross-vendor models (Claude/GPT/Grok) directly from this VM | Execute controlled experiments using Google-managed Antigravity subagents + provide ready-to-run `wp-agent-benchmark` integration overlay for multi-model Harbor runs; document single-model-family scope transparently in `docs/research-report.md` | No |
| BLK-004 | Medium | `wpai-cli@0.2.2` is not on npm (latest is `0.2.1`); `0.3.0` is now promoted to `main` ([PR #38](https://github.com/patilswapnilv/wp-agent-experience/pull/38), `4fad689`). `publish.yml` runs for tag `v0.2.2` failed: run 46151698256 `E404` on `PUT /wpai-cli`, run 46153878617 `ENEEDAUTH`; no `NPM_TOKEN` secret and npm Trusted Publishing (OIDC) was not accepted by the registry | Users installing from npm get `0.2.1` until `v0.3.0` is tagged and published | Maintainer must configure the npm Trusted Publisher for this repo/workflow (or set `NPM_TOKEN`), then tag `v0.3.0` on `main` (`4fad689`) to publish. Not done by agents | Yes (sponsor/maintainer) |

## Resolved Blockers

| ID | Description | Resolution | Resolved At (UTC) |
|---|---|---|---|
| BLK-000 | `@php-wasm/node-*@3.1.66` required `node >= 24.18.0` while early hosts ran Node 22 (`EBADENGINE`) | **Resolved (P2.4):** project + `wpai-cli` `engines.node` set to `>=24.18.0`; CI jobs use Node 24; `ENVIRONMENT.md` documents the pin. Do not ignore `EBADENGINE` — upgrade Node. | 2026-11-30 |
| BLK-003 | Subagent rate limit (`resource_exhausted`) hit after Run 33/36 (`09:31:25Z`) | After rate-limit recovery, clean sandboxes for the final 3 Condition C negative controls (`C-docs-1`, `C-page-2`, `C-app-3`) ran cleanly to completion on `inherit`. | 2026-11-26T11:04:23Z |
