# Benchmark Results — Artifact Paths

All rates and timings in this tree must come from **actual recorded runs**. Do not invent Harbor or cross-vendor numbers.

## Existing Evidence (Committed)

| Path | Contents |
|---|---|
| `runs.jsonl` | Main 36-run study (Conditions A/B/C × 12 prompts) |
| `summary.json` | Regenerated from `runs.jsonl` via `analyze.py` |
| `runs-heldout.jsonl` | Held-out 27-run study (A/C/D × 9 stratified prompts) |
| `summary-heldout.json` | Regenerated from `runs-heldout.jsonl` |
| `artifact-manifest.json` | Artifact inventory for recorded trials |
| `wpab-choose-export.jsonl` | Upstream `choose-run.schema.json` export of main runs |

## Harbor Placeholders (Not Yet Populated)

These paths are reserved for Phase P0-B multi-vendor Harbor trials. Files are **absent until real runs complete**.

| Path pattern | Purpose |
|---|---|
| `runs-harbor.jsonl` | Combined Harbor trials (optional single file) |
| `runs-harbor-<vendor>.jsonl` | Per vendor/agent-family Harbor trials (preferred when comparing ≥2 families) |
| `summary-harbor.json` | Summary regenerated from combined Harbor JSONL |
| `summary-harbor-<vendor>.json` | Per-vendor Harbor summary |
| `wpab-choose-export-harbor.jsonl` | Optional upstream schema export of Harbor runs |

See the runbook: [`../wpab-integration/README.md`](../wpab-integration/README.md).

## Regenerate Commands

```bash
# From repository root
python3 benchmarks/harness/analyze.py \
  --input benchmarks/results/runs.jsonl \
  --output benchmarks/results/summary.json

python3 benchmarks/harness/analyze.py \
  --input benchmarks/results/runs-heldout.jsonl \
  --output benchmarks/results/summary-heldout.json

# Only after real Harbor JSONL exists:
python3 benchmarks/harness/analyze.py \
  --input benchmarks/results/runs-harbor.jsonl \
  --output benchmarks/results/summary-harbor.json

python3 benchmarks/wpab-integration/export_to_wpab.py \
  --input benchmarks/results/runs-harbor.jsonl \
  --output benchmarks/results/wpab-choose-export-harbor.jsonl \
  --batch YYYY-MM
```
