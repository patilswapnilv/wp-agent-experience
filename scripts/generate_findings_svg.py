"""Draw docs/assets/findings.svg (the README hero) from site/data/metrics.json.

Three headline numbers and one dot per baseline build. Light and dark via prefers-color-scheme.

    python3 scripts/generate_findings_svg.py           # write
    python3 scripts/generate_findings_svg.py --check   # exit 1 if stale
"""
import argparse
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/assets/findings.svg"
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def pct(x):
    return f"{round(x * 100)}%"


def render(m):
    c, g, d = m["choose"], m["guidance"], m["discovery"]
    full = next(x for x in g["conditions"] if x["id"] == "skill_registry_cli")
    base = next(x for x in g["conditions"] if x["id"] == "baseline")
    a = d["briefs"]["A"]
    w, cols = 960, 3
    colw = (w - 80) / cols
    stats = [
        ("BASELINE · OCT 2026", pct(c["wordpress"]["rate"]), "num",
         [f'of {c["builds"]} agent-built sites from', "WordPress-suited briefs used it"]),
        ("CONTROLLED TRIALS · WPAI", pct(full["suitable"]["rate"]), "num hot",
         ["of suitable briefs chose WordPress", f'with fit guidance, up from {pct(base["suitable"]["rate"])}']),
        ("OPEN WEB · DEC 2026", f'{a["shortlisted"]["k"]}/{a["shortlisted"]["n"]}', "num vio",
         ["shortlisted it for a community", f'site; {a["first"]["k"]} ranked it first']),
    ]
    parts = []
    for i, (label, value, cls, lines) in enumerate(stats):
        x = 40 + i * colw
        parts.append(f'<text class="lab" x="{x:.0f}" y="64">{escape(label)}</text>')
        parts.append(f'<text class="{cls}" x="{x:.0f}" y="150">{escape(value)}</text>')
        for j, line in enumerate(lines):
            parts.append(f'<text class="cap" x="{x:.0f}" y="{184 + j * 20}">{escape(line)}</text>')
        if i:
            parts.append(f'<line class="rule" x1="{x - 16:.0f}" y1="44" x2="{x - 16:.0f}" y2="214"/>')
    total, hot = c["builds"], c["named_afterwards"]["k"]
    per_row, r, gap = 49, 6.5, 17.6
    y0 = 262
    for i in range(total):
        cx = 40 + r + (i % per_row) * gap
        cy = y0 + (i // per_row) * gap
        parts.append(f'<circle class="{"dot hot" if i < hot else "dot"}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r}"/>')
    rows = (total + per_row - 1) // per_row
    ky = y0 + rows * gap + 14
    parts.append(f'<circle class="dot hot" cx="{40 + r}" cy="{ky - 4}" r="{r}"/><text class="cap" x="{60}" y="{ky}">'
                 f'Each dot is one build. Orange: never weighed WordPress while deciding, named it only when asked afterwards ({hot}). None used it.</text>')
    h = ky + 34
    style = (f".bg{{fill:#f8fafc}}.lab{{font:500 12px {MONO};letter-spacing:.12em;fill:#c2410c}}"
             f".num{{font:400 76px {SERIF};fill:#0f172a}}.hot{{fill:#c2410c}}.vio{{fill:#7e22ce}}"
             f".cap{{font:400 14.5px {SANS};fill:#475569}}.rule{{stroke:#e2e8f0}}.dot{{fill:#cbd5e1}}.dot.hot{{fill:#c2410c}}"
             f".bar{{fill:#c2410c}}"
             f"@media (prefers-color-scheme:dark){{.bg{{fill:#0f172a}}.lab,.hot,.dot.hot,.bar{{fill:#fb923c}}.num{{fill:#f8fafc}}"
             f".vio{{fill:#c084fc}}.cap{{fill:#cbd5e1}}.rule{{stroke:#334155}}.dot{{fill:#475569}}}}")
    alt = (f'{pct(c["wordpress"]["rate"])} of {c["builds"]} agent-built sites used WordPress; neutral fit guidance moved suitable briefs '
           f'from {pct(base["suitable"]["rate"])} to {pct(full["suitable"]["rate"])}; {a["shortlisted"]["k"]} of {a["shortlisted"]["n"]} models '
           f'shortlisted WordPress on the open web and {a["first"]["k"]} ranked it first.')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:.0f}" width="{w}" height="{h:.0f}" role="img" aria-label="{escape(alt)}">\n'
            f'<title>{escape(alt)}</title><style>{style}</style>\n'
            f'<rect class="bg" width="{w}" height="{h:.0f}" rx="16"/><rect class="bar" width="{w}" height="6" rx="3"/>\n'
            + "\n".join(parts) + "\n</svg>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    svg = render(json.loads((ROOT / "site/data/metrics.json").read_text(encoding="utf-8")))
    if args.check:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != svg:
            print("docs/assets/findings.svg is stale: run python3 scripts/generate_findings_svg.py", file=sys.stderr)
            return 1
        print("findings.svg: ok")
        return 0
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
