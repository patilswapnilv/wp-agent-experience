#!/usr/bin/env python3
"""Validate the Condition A–D spec and print the Harbor run plan (Option 1: in-image project context).

Read-only: starts no agents, builds no images, reads no secrets.

    python3 benchmarks/wpab-integration/conditions.py --prompt-set main
"""
import argparse
import hashlib
import json
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent
# Neutral arms (A, D) must never name any of these.
BANNED_IN_NEUTRAL = ("wordpress", "skill", "registry", "wpai", "playground", "blueprint", "/opt/wpai")
# No arm may coach the negative controls toward or away from a platform.
COACHING = ("always choose", "you should use wordpress", "use wordpress for", "do not use wordpress", "avoid wordpress")
PROMPT_FILES = {"main": BENCH / "prompts.json", "heldout": BENCH / "prompts-heldout.json"}
EXPECTED_CONTEXT_FILES = ["AGENTS.md", "CLAUDE.md", "GEMINI.md"]


def load_spec(path=HERE / "conditions.toml"):
    return tomllib.loads(Path(path).read_text())["condition"]


def read_prompt(cond, root=HERE):
    return (root / cond["system_prompt"]).read_bytes()


def validate(conds, root=HERE):
    """Return a list of guardrail violations (empty means OK)."""
    errs = []
    by = {c["id"]: c for c in conds}
    if sorted(by) != ["A", "B", "C", "D"]:
        return [f"expected conditions A,B,C,D; got {sorted(by)}"]
    for c in conds:
        if not (root / c["system_prompt"]).is_file():
            errs.append(f"{c['id']}: missing system prompt {c['system_prompt']}")
    if errs:
        return errs
    if read_prompt(by["A"], root) != read_prompt(by["D"], root):
        errs.append("D system prompt must be byte-identical to A")
    if by["A"]["image"] != "base":
        errs.append("A must use the unmodified base image")
    if by["D"]["image"] == by["B"]["image"]:
        errs.append("D must use its own silent image (no AGENTS.md/CLAUDE.md/GEMINI.md context files in /app)")
    if by["D"].get("overlay_condition") != "D":
        errs.append("D must set overlay_condition = 'D'")
    for cid in ("A", "D"):
        if by[cid].get("context_files"):
            errs.append(f"{cid}: neutral/unprompted arm must not write project context_files into /app")
    for cid in ("B", "C"):
        if sorted(by[cid].get("context_files") or []) != EXPECTED_CONTEXT_FILES:
            errs.append(f"{cid}: expected context_files {EXPECTED_CONTEXT_FILES}")
    for cid in ("A", "D"):
        text = read_prompt(by[cid], root).decode().lower()
        for term in BANNED_IN_NEUTRAL:
            if term in text:
                errs.append(f"{cid}: neutral prompt mentions '{term}'")
    for c in conds:
        text = read_prompt(c, root).decode().lower()
        for term in COACHING:
            if term in text:
                errs.append(f"{c['id']}: system prompt contains coaching phrase '{term}'")
    return errs


def load_prompts(prompt_set):
    data = json.loads(PROMPT_FILES[prompt_set].read_text())
    items = data["prompts"]
    if prompt_set == "heldout":  # Harbor default is the stratified 9-prompt eval subset
        items = [p for p in items if p.get("eval_subset")]
    return items


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prompt-set", choices=sorted(PROMPT_FILES), default="main")
    ap.add_argument("--attempts", type=int, default=2)
    ap.add_argument("--agents", type=int, default=1, help="number of agents, for the run count")
    ap.add_argument("--conditions", default="A,B,C,D")
    args = ap.parse_args(argv)
    conds = load_spec()
    errs = validate(conds)
    if errs:
        print("Guardrail violations:", *errs, sep="\n  - ")
        return 1
    chosen = [c for c in conds if c["id"] in args.conditions.split(",")]
    prompts = load_prompts(args.prompt_set)
    n = len(prompts)
    print(f"Prompt set: {args.prompt_set} ({n} prompts)")
    for c in chosen:
        sha = hashlib.sha256(read_prompt(c)).hexdigest()[:12]
        ctx = ",".join(c.get("context_files") or []) or "(none)"
        print(f"  {c['id']}: {c['label']:<32} image={c['image']:<26} ctx={ctx:<30} sha256={sha}")
    total = len(chosen) * n * args.attempts * args.agents
    print(f"Runs: {len(chosen)} conditions x {n} prompts x {args.attempts} attempts x {args.agents} agents = {total}")
    print("No agents were started.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
