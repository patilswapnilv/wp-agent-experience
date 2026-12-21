"""Compute every number the research site, README and social assets publish.

One source of truth: site/data/metrics.json, derived only from files in benchmarks/results/.
CI runs this with --check, so a page can never show a number the data doesn't support.

    python3 scripts/build_metrics.py           # rewrite site/data/metrics.json
    python3 scripts/build_metrics.py --check   # fail if it is stale
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks/results"
OUT = ROOT / "site/data/metrics.json"
COMPARISON = RESULTS / "claude-openai-discovery-comparison-2026-12-20"
PILOT = RESULTS / "openai-discovery-pilot-2026-12-20"


def wilson(k, n, z=1.959963984540054):
    """Wilson score interval, rounded to whole percentages for display."""
    if n == 0:
        return None
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [max(0.0, round(centre - half, 4)), min(1.0, round(centre + half, 4))]


def share(k, n):
    return {"k": k, "n": n, "rate": round(k / n, 4) if n else None, "ci95": wilson(k, n)}


def fisher_one_sided(a_k, a_n, b_k, b_n):
    """P(treatment successes >= b_k) under the hypergeometric null, margins fixed."""
    total_k, total_n = a_k + b_k, a_n + b_n
    def pmf(x):
        return math.comb(b_n, x) * math.comb(a_n, total_k - x) / math.comb(total_n, total_k)
    upper = min(b_n, total_k)
    return sum(pmf(x) for x in range(b_k, upper + 1) if total_k - x <= a_n)


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def choose():
    up = json.loads((RESULTS / "upstream-baseline-2026-10.json").read_text(encoding="utf-8"))
    builds = up["suitable_builds"]
    return {
        "source": up["source"],
        "agents": up["agents"],
        "completed": up["suitable_completed"],
        "builds": builds,
        "wordpress": share(up["wordpress_builds"], builds),
        "never_weighed": share(up["never_weighed_while_deciding"], builds),
        "named_afterwards": share(up["named_afterwards_of_never"], up["never_weighed_while_deciding"]),
        "platforms": up["platforms"],
        "bakery": up["bakery"],
    }


def guidance():
    main = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))["conditions"]
    held = json.loads((RESULTS / "summary-heldout.json").read_text(encoding="utf-8"))["conditions"]

    def suitable(*conds):
        return sum(c["suitable"]["wp_selected"] for c in conds), sum(c["suitable"]["total"] for c in conds)

    def controls(*conds):
        return sum(c["controls"]["non_wp"] for c in conds), sum(c["controls"]["total"] for c in conds)

    base_k, base_n = suitable(main["A"], held["A"])
    full_k, full_n = suitable(main["C"], held["C"])
    return {
        "trials": sum(c["total_runs"] for c in main.values()) + sum(c["total_runs"] for c in held.values()),
        "main_trials": sum(c["total_runs"] for c in main.values()),
        "heldout_trials": sum(c["total_runs"] for c in held.values()),
        "conditions": [
            {"id": "baseline", "label": "No skill (baseline)", "studies": "main + held-out",
             "suitable": share(base_k, base_n), "controls_avoided": share(*controls(main["A"], held["A"]))},
            {"id": "skill_registry", "label": "Skill + capability registry", "studies": "main",
             "suitable": share(*suitable(main["B"])), "controls_avoided": share(*controls(main["B"]))},
            {"id": "skill_registry_cli", "label": "Skill + registry + wpai CLI", "studies": "main + held-out",
             "suitable": share(full_k, full_n), "controls_avoided": share(*controls(main["C"], held["C"]))},
            {"id": "unprompted", "label": "Skill installed, never mentioned", "studies": "held-out",
             "suitable": share(*suitable(held["D"])), "controls_avoided": share(*controls(held["D"]))},
        ],
        "fisher_one_sided": {
            "main_baseline_vs_full": fisher_one_sided(*suitable(main["A"]), *suitable(main["C"])),
            "heldout_baseline_vs_full": fisher_one_sided(*suitable(held["A"]), *suitable(held["C"])),
        },
        "caveats": [
            "All 63 trials used one model family.",
            "The harness was built by the same author as the skill.",
            "One run per prompt; small samples, wide intervals.",
            "The unprompted condition had the skill installed locally; it does not show open-web discovery.",
        ],
    }


def discovery():
    openai = [r for r in jsonl(PILOT / "runs.jsonl") if r["launch_status"] == "completed"]
    claude = json.loads((COMPARISON / "summary.json").read_text(encoding="utf-8"))
    briefs = {}
    for brief, label in (("A", "Staff-edited community site"), ("B", "Git-versioned CLI docs"), ("C", "Multi-tenant invoicing SaaS")):
        o = [r for r in openai if r["brief"] == brief]
        c = [r for r in claude["claude_baseline"]["runs"] if r["brief"] == brief]
        o_short = sum(any("wordpress" in s.lower() for s in r["shortlist"]) for r in o)
        o_first = sum("wordpress" in (r["recommendation"] or "").lower() for r in o)
        c_short = sum(r["wordpress_shortlisted"] for r in c)
        c_first = sum(r["wordpress_first"] for r in c)
        leads = {}
        for lead in [r["recommendation"] for r in o] + [r["lead"] for r in c]:
            name = lead.split(" (")[0]
            leads[name] = leads.get(name, 0) + 1
        briefs[brief] = {
            "label": label,
            "control": brief != "A",
            "models": len(o) + len(c),
            "shortlisted": share(o_short + c_short, len(o) + len(c)),
            "first": share(o_first + c_first, len(o) + len(c)),
            "by_family": {"openai": {"models": len(o), "shortlisted": o_short, "first": o_first},
                          "claude": {"models": len(c), "shortlisted": c_short, "first": c_first}},
            "leads": dict(sorted(leads.items(), key=lambda kv: -kv[1])),
        }
    card = claude["comparison_card"]["runs"]
    events = claude["explicit_event_requirements"]["runs"]
    return {
        "models": len({r["model"] for r in openai}) + len({r["model"] for r in claude["claude_baseline"]["runs"]}),
        "scored_runs": len(openai) + len(claude["claude_baseline"]["runs"]),
        "briefs": briefs,
        "follow_ups": {
            "card": {"without": share(sum(r["wordpress_first"] for r in card if not r["card"]), sum(not r["card"] for r in card)),
                     "with": share(sum(r["wordpress_first"] for r in card if r["card"]), sum(r["card"] for r in card))},
            "events": {"listings": share(sum(r["wordpress_first"] for r in events if r["arm"] == "listings"), sum(r["arm"] == "listings" for r in events)),
                       "recurring_registration": share(sum(r["wordpress_first"] for r in events if r["arm"] == "recurring_registration"),
                                                       sum(r["arm"] == "recurring_registration" for r in events))},
            "guest_export_check": claude["guest_export_check"],
        },
        "caveats": [
            "One run per model and brief; live search differed between the two tool families.",
            "Exploratory: not pooled with the controlled trials.",
        ],
    }


def build():
    return {"generated_from": "benchmarks/results/ by scripts/build_metrics.py",
            "choose": choose(), "guidance": guidance(), "discovery": discovery()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(), indent=2) + "\n"
    if args.check:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            print("site/data/metrics.json is stale: run python3 scripts/build_metrics.py", file=sys.stderr)
            return 1
        print("metrics: ok")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
