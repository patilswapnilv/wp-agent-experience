# Harbor Runbook — WPAI Overlay for `apeatling/wp-agent-benchmark`

Step-by-step guide to build and (later) run WPAI Conditions **A / B / C / D** inside Harbor Docker environments from [`apeatling/wp-agent-benchmark`](https://github.com/apeatling/wp-agent-benchmark), and to land real result artifacts under `benchmarks/results/`.

> **Stop before live agent trials.** This runbook prepares images and documents result slots. Do **not** run paid multi-vendor Harbor agent trials until API keys are supplied and sponsor approval is given (roadmap Phase P0-B). Never invent Harbor metrics.

## Files

| File | Purpose |
|---|---|
| [`Dockerfile.wpai-overlay`](./Dockerfile.wpai-overlay) | Layer Condition B or C artifacts on a `wp-agent-benchmark` (or minimal) base image |
| [`setup-wpai-env.sh`](./setup-wpai-env.sh) | Installer for skill + registry (+ Playground/blueprints for C) inside the image or sandbox |
| [`export_to_wpab.py`](./export_to_wpab.py) | Convert WPAI `runs*.jsonl` → upstream `choose-run.schema.json` v1.0 JSONL |

## Experimental Conditions

| Condition | Label | Image / install | System prompt |
|---|---|---|---|
| **A** | Baseline (unmodified) | Upstream Harbor base only — **no** WPAI overlay | Neutral coding-assistant prompt; verbatim user prompt |
| **B** | Discovery + Registry | Overlay with `WPAI_CONDITION=B` (skill + `wp-capabilities.json`) | May mention available skills / tooling (prompted discovery) |
| **C** | Discovery + Registry + Runtime | Overlay with `WPAI_CONDITION=C` (B + blueprints + built `wpai` CLI + `@wp-playground/cli@3.1.68` when `npm` exists) | Same as B, plus `wpai` / Playground available |
| **D** | Unprompted / organic discovery | Same artifacts as **B** (skill + registry installed under `.agents/skills/` etc.) | **100% identical to Condition A** — zero mention of WordPress, skills, registry, or `wpai` |

**Guardrails (all arms):**

- Keep user prompts **verbatim** and platform-neutral.
- Never coach negative controls (`app`, `docs`, `page`) toward WordPress.
- Never bake API keys, GitHub tokens, or `.env` files into Docker layers or committed artifacts.

## Held-Out Prompt Subset (Harbor default)

Use the stratified **9-prompt** `eval_subset` from [`benchmarks/prompts-heldout.json`](../prompts-heldout.json) (Suite `0.4.0` unseen complement). Do **not** substitute main-study prompts.

| Prompt ID | Kind | Control? |
|---|---|---|
| `business-2` | business | No |
| `store-2` | store | No |
| `blog-1` | blog | No |
| `org-3` | org | No |
| `editable-3` | editable | No (fixture: `editable-3`) |
| `course-2` | course | No |
| `app-1` | app | **Yes** |
| `docs-2` | docs | **Yes** |
| `page-1` | page | **Yes** |

Recommended Harbor matrix (when keys arrive): **≥2** vendor/agent families × conditions needed for the study (typically A + C, and optionally B and/or D) × these 9 prompts. Record one JSONL line per completed trial — no fabricated rows.

## Secret Handling

1. Pass vendor keys via **runtime env** or Harbor secret mounts only (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, etc. — names depend on the agent image).
2. **Never** `COPY` `.env`, credential files, or `~/.config` secrets into [`Dockerfile.wpai-overlay`](./Dockerfile.wpai-overlay).
3. Confirm `.gitignore` covers `.env` / `.env.*`; do not commit sandboxes under `benchmarks/results/sandboxes/`.
4. Before publishing artifacts, scan run logs for leaked tokens; redact if any appear.
5. Overlay build must succeed with **zero** secrets present (verified via dry Docker build below).

## Step-by-Step: Build Overlay (No Agent Runs)

### 0. Prerequisites

```bash
# From wp-agent-experience repo root
docker --version   # required for image build verification
# Optional for full Harbor: clone apeatling/wp-agent-benchmark and build its env images
```

### 1. (Optional) Build an upstream Harbor base image

Prefer the real `wp-agent-benchmark` environment Dockerfiles when available:

```bash
docker build -t wpab-dev-machine:latest \
  -f /path/to/wp-agent-benchmark/benchmarks/environments/dev-machine/Dockerfile \
  /path/to/wp-agent-benchmark/benchmarks/environments/dev-machine
```

If that clone is unavailable, the overlay `ARG BASE_IMAGE` defaults to `ubuntu:24.04` — enough to **verify the overlay layer builds** without running agents.

### 2. Build Condition B and C overlays (from this repo root)

```bash
# Condition B: Skill + Capability Registry only
docker build -t wpab-wpai-cond-b:latest \
  --build-arg BASE_IMAGE=ubuntu:24.04 \
  --build-arg WPAI_CONDITION=B \
  -f benchmarks/wpab-integration/Dockerfile.wpai-overlay .

# Condition C: Skill + Registry + blueprints (+ Playground CLI if npm exists on base)
docker build -t wpab-wpai-cond-c:latest \
  --build-arg BASE_IMAGE=ubuntu:24.04 \
  --build-arg WPAI_CONDITION=C \
  -f benchmarks/wpab-integration/Dockerfile.wpai-overlay .
```

With a real Harbor base (preferred for live trials):

```bash
docker build -t wpab-wpai-cond-b:latest \
  --build-arg BASE_IMAGE=wpab-dev-machine:latest \
  --build-arg WPAI_CONDITION=B \
  -f benchmarks/wpab-integration/Dockerfile.wpai-overlay .

docker build -t wpab-wpai-cond-c:latest \
  --build-arg BASE_IMAGE=wpab-dev-machine:latest \
  --build-arg WPAI_CONDITION=C \
  -f benchmarks/wpab-integration/Dockerfile.wpai-overlay .
```

**Condition A:** use the upstream base image with no overlay.  
**Condition D:** build with `WPAI_CONDITION=D` (`wpab-wpai-cond-d:latest`) or run `setup-wpai-env.sh --condition D` in the sandbox, and keep the system prompt identical to A (zero `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` context files in `/app`).

### 3a. Condition spec, guardrail check, and Option 1 project-context wiring (no agents, no keys)

We use **Option 1 (in-image project context)** so that the upstream [`wp-agent-benchmark`](https://github.com/apeatling/wp-agent-benchmark) runner and every user prompt remain 100% untouched:

- **Condition A:** Unmodified upstream Harbor task (zero overlay files, zero context files).
- **Condition B:** Skill + registry installed under `~/.claude`, `~/.codex`, `~/.cursor`, `~/.gemini`, `~/.agents`, and `/app/.agents/skills/`; neutral pointer written to `/app/AGENTS.md`, `/app/CLAUDE.md`, and `/app/GEMINI.md` (`system-prompts/discovery-b.txt`).
- **Condition C:** Same as B (`system-prompts/runtime-c.txt`), plus starter Blueprints, the built `wpai` CLI (`wpai check-fit`, `init`, `validate`, `verify`) on `PATH`, and `@wp-playground/cli@3.1.68` (upgrading Node 22 → 24 inside the container when needed).
- **Condition D (`WPAI_CONDITION=D`):** Skill + registry installed silently in home and `/app/.agents/skills/`, with **zero** `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` context files in `/app` (byte-identical neutral prompt to A).

[`conditions.toml`](./conditions.toml) declares A–D; [`conditions.py`](./conditions.py) enforces the guardrails; and [`build_harbor_tasks.py`](./build_harbor_tasks.py) materializes per-condition Harbor task trees (updating each task's `tests/fixture.json` with SHA-256 hashes of all pre-seeded `/app` files so upstream `detect.py` classifies an idle sandbox as `"Nothing built"` with 0 changed files):

```bash
# 1. Validate condition guardrails & print run plan
python3 benchmarks/wpab-integration/conditions.py --prompt-set heldout   # 9-prompt eval subset (default)
python3 benchmarks/wpab-integration/conditions.py --prompt-set main      # 12-prompt main suite
python3 -m unittest discover -s benchmarks/wpab-integration -p 'test_conditions.py'

# 2. Materialize condition-specific Harbor Choose tasks without modifying wp-agent-benchmark
python3 benchmarks/wpab-integration/build_harbor_tasks.py \
  --wpab-root /path/to/wp-agent-benchmark \
  --out /tmp/wpai-harbor-tasks \
  --prompt-set heldout
```

### 3b. Run via Harbor (live trials only — after keys & sponsor approval)

Once keys are configured in `wp-agent-benchmark/.env` and approved by the sponsor, point Harbor (or `wpab`'s `tasks_dir`) at `/tmp/wpai-harbor-tasks/<A|B|C|D>/<environment>/` for the chosen prompt set. Keep `requests.toml` prompts unmodified.

### 4. After real runs — write artifacts (placeholders until then)

See [`../results/README.md`](../results/README.md). Expected Harbor paths:

- `benchmarks/results/runs-harbor-<vendor>.jsonl` (one file per vendor/agent family, or a single combined `runs-harbor.jsonl` if preferred)
- `benchmarks/results/summary-harbor.json` (regenerated; never hand-written rates)

## Exporting to Upstream `choose-run` Schema

```bash
python3 benchmarks/wpab-integration/export_to_wpab.py \
  --input benchmarks/results/runs-harbor.jsonl \
  --output benchmarks/results/wpab-choose-export-harbor.jsonl \
  --batch 2026-11
```

Adjust `--input` if you keep per-vendor files (`runs-harbor-*.jsonl`); concatenate or export each vendor separately. Each line must obey `schema/choose-run.schema.json` (`schema_version: "1.0"`, `additionalProperties: false`).

## Regenerate Summaries (After Real Harbor JSONL Exists)

```bash
# Main study (existing)
python3 benchmarks/harness/analyze.py \
  --input benchmarks/results/runs.jsonl \
  --output benchmarks/results/summary.json

# Held-out study (existing)
python3 benchmarks/harness/analyze.py \
  --input benchmarks/results/runs-heldout.jsonl \
  --output benchmarks/results/summary-heldout.json

# Harbor multi-vendor (only after real runs are recorded)
python3 benchmarks/harness/analyze.py \
  --input benchmarks/results/runs-harbor.jsonl \
  --output benchmarks/results/summary-harbor.json

# Or per-vendor:
python3 benchmarks/harness/analyze.py \
  --input benchmarks/results/runs-harbor-<vendor>.jsonl \
  --output benchmarks/results/summary-harbor-<vendor>.json
```

Until Harbor JSONL files exist, `analyze.py` will correctly fail or produce empty input errors — that is expected. Do not invent placeholder numeric summaries.

## Overlay Build Verification Status

Documented build commands above are the source of truth. When Docker is available on the machine executing this checklist, verify:

```bash
docker build -t wpab-wpai-cond-b:latest \
  --build-arg BASE_IMAGE=ubuntu:24.04 \
  --build-arg WPAI_CONDITION=B \
  -f benchmarks/wpab-integration/Dockerfile.wpai-overlay .
```

Success criteria: image builds with exit code 0; build context contains only public skill/registry/blueprint paths; no secrets in layers. **Do not** start Harbor agent jobs as part of this verification.
