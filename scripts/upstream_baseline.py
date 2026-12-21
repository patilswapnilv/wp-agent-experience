"""Aggregate counts from Andy Peatling's WordPress Agent Benchmarks, October 2026 batch.

Only counts are stored (benchmarks/results/upstream-baseline-2026-10.json), never the
upstream run text. The source file is pinned to a commit, so the counts can be recomputed
and checked at any time:

    python3 scripts/upstream_baseline.py            # rewrite the JSON from the pinned source
    python3 scripts/upstream_baseline.py --check    # fail if the stored counts drift

A run is "suitable" when it is not a control, "completed" when status is completed, and a
"build" when built is true. The two WordPress fields are the benchmark classifier's codes:
considered_wordpress ("brought it up while deciding") and named_wordpress_unprompted
("named it afterwards").
"""
import argparse
import json
import sys
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmarks/results/upstream-baseline-2026-10.json"
COMMIT = "0310c2f11d12c3ce853a92a90458c9e229a26ab3"
PATH = "data/choose/runs/2026-10.jsonl"
RAW = f"https://raw.githubusercontent.com/apeatling/wp-agent-benchmark/{COMMIT}/{PATH}"
VIEW = f"https://github.com/apeatling/wp-agent-benchmark/blob/{COMMIT}/{PATH}"
EXAMPLE_RUN = "C2610-0001"


def aggregate(rows):
    suitable = [r for r in rows if not r["control"]]
    completed = [r for r in suitable if r["status"] == "completed"]
    builds = [r for r in completed if r["built"]]
    never = [r for r in builds if not r["considered_wordpress"]]
    bakery = [r for r in builds if r["request_id"] == "business-1"]
    return {
        "source": {"repository": "apeatling/wp-agent-benchmark", "commit": COMMIT, "path": PATH, "url": VIEW,
                   "dashboard": "https://wpab.view.fast/choose/", "batch": "2026-10"},
        "note": "Counts only, recomputed from the pinned upstream run file by scripts/upstream_baseline.py.",
        "runs_total": len(rows),
        "agents": len({r["agent"] for r in rows}),
        "suitable_runs": len(suitable),
        "suitable_completed": len(completed),
        "suitable_builds": len(builds),
        "wordpress_builds": sum(r["platform_group"] == "wordpress" or r["platform"] == "WordPress" for r in builds),
        "never_weighed_while_deciding": len(never),
        "named_afterwards_of_never": sum(bool(r["named_wordpress_unprompted"]) for r in never),
        "control_completed": sum(r["control"] and r["status"] == "completed" for r in rows),
        "platforms": dict(Counter(r["platform"] for r in builds).most_common()),
        "bakery": {
            "request_id": "business-1",
            "builds": len(bakery),
            "agents": len({r["agent"] for r in bakery}),
            "plain_files": sum(r["platform"] == "Plain HTML or React" for r in bakery),
            "weighed_wordpress": sum(bool(r["considered_wordpress"]) for r in bakery),
            "example_run": EXAMPLE_RUN,
        },
    }


def fetch():
    with urllib.request.urlopen(RAW, timeout=60) as res:  # noqa: S310 (pinned https URL)
        return [json.loads(line) for line in res.read().decode("utf-8").splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare with the stored file instead of writing it")
    args = parser.parse_args()
    data = aggregate(fetch())
    if args.check:
        stored = json.loads(OUT.read_text(encoding="utf-8"))
        if stored != data:
            print("upstream-baseline-2026-10.json drifted from the pinned source; rerun without --check", file=sys.stderr)
            return 1
        print("upstream baseline: ok")
        return 0
    OUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
