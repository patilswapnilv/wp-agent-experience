#!/usr/bin/env python3
"""Generate docs/assets/results-chart.svg directly from benchmark summary JSONs.

Usage:
  python3 scripts/generate-results-chart.py          # write docs/assets/results-chart.svg
  python3 scripts/generate-results-chart.py --check  # exit 1 if SVG differs from JSON data
"""

from __future__ import annotations

import argparse
import html
import json
import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MAIN_SUMMARY_PATH = REPO_ROOT / "benchmarks" / "results" / "summary.json"
HELDOUT_SUMMARY_PATH = REPO_ROOT / "benchmarks" / "results" / "summary-heldout.json"
DEFAULT_OUT_PATH = REPO_ROOT / "docs" / "assets" / "results-chart.svg"

Z_95 = 1.959963984540054


def wilson_ci(k: int, n: int) -> tuple[float, float]:
    """Compute 95% Wilson score confidence interval for k successes in n trials."""
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    z2 = Z_95 * Z_95
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (Z_95 * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def load_rows(main_data: dict, held_data: dict) -> tuple[list[dict], dict]:
    main_c = main_data["conditions"]
    held_c = held_data["conditions"]

    def runs_in(arms: list[dict]) -> int:
        return sum(int(a["total_runs"]) for a in arms)

    def combine(arms: list[dict]) -> dict:
        suit_k = sum(a["suitable"]["wp_selected"] for a in arms)
        suit_n = sum(a["suitable"]["total"] for a in arms)
        ctrl_k = sum(a["controls"]["non_wp"] for a in arms)
        ctrl_n = sum(a["controls"]["total"] for a in arms)
        ver_k = sum(a["functional_verification"]["passed"] for a in arms)
        ver_n = sum(a["functional_verification"]["evaluated"] for a in arms)
        wp_ver_k = sum(a["functional_verification"]["wp_passed"] for a in arms)
        wp_ver_n = sum(a["functional_verification"]["wp_evaluated"] for a in arms)
        return {
            "suitable": (suit_k, suit_n, wilson_ci(suit_k, suit_n)),
            "controls": (ctrl_k, ctrl_n, wilson_ci(ctrl_k, ctrl_n)),
            "verified": (ver_k, ver_n, wp_ver_k, wp_ver_n),
        }

    rows = [
        {
            "title": "Baseline: no skill",
            "subtitle": f"Condition A (main + held-out, n = {runs_in([main_c['A'], held_c['A']])})",
            **combine([main_c["A"], held_c["A"]]),
        },
        {
            "title": "Skill + capability registry",
            "subtitle": f"Condition B (main study, n = {runs_in([main_c['B']])})",
            **combine([main_c["B"]]),
        },
        {
            "title": "Skill + registry + wpai CLI",
            "subtitle": f"Condition C (main + held-out, n = {runs_in([main_c['C'], held_c['C']])})",
            **combine([main_c["C"], held_c["C"]]),
        },
        {
            "title": "Skill installed, never mentioned",
            "subtitle": f"Condition D (unprompted held-out, n = {runs_in([held_c['D']])})",
            **combine([held_c["D"]]),
        },
    ]

    meta = {
        "total_runs": int(main_data["total_runs"]) + int(held_data["total_runs"]),
        "main_runs": int(main_data["total_runs"]),
        "heldout_runs": int(held_data["total_runs"]),
        "p_main": float(main_data["comparisons"]["C_vs_A"]["fisher_exact"]["p_one_sided_greater"]),
        "p_heldout": float(held_data["comparisons"]["D_vs_A"]["fisher_exact"]["p_one_sided_greater"]),
    }
    return rows, meta


def fmt_pct(k: int, n: int) -> str:
    if n == 0:
        return "0%"
    pct = (k / n) * 100.0
    if abs(pct - round(pct)) < 0.05:
        return f"{int(round(pct))}%"
    return f"{pct:.1f}%"


def join_with_and(parts: list[str]) -> str:
    """Join phrases as 'a, b, and c' (Oxford comma), matching the published chart text."""
    if len(parts) <= 1:
        return "".join(parts)
    if len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    return ", ".join(parts[:-1]) + f", and {parts[-1]}"


DESC_LABELS = [
    "Baseline",
    "Skill + registry",
    "Skill + registry + wpai CLI",
    "unprompted discovery",
]


def render_svg(rows: list[dict], meta: dict) -> str:
    desc_labels = [
        DESC_LABELS[i] if i < len(DESC_LABELS) else str(row["title"]) for i, row in enumerate(rows)
    ]
    ctrl_k_total = sum(row["controls"][0] for row in rows)
    ctrl_n_total = sum(row["controls"][1] for row in rows)
    if ctrl_n_total > 0 and ctrl_k_total == ctrl_n_total:
        desc_specificity = "100% negative-control specificity across all arms"
    else:
        desc_specificity = (
            f"negative-control specificity of {ctrl_k_total}/{ctrl_n_total} "
            f"({fmt_pct(ctrl_k_total, ctrl_n_total)}) across all arms"
        )
    width = 960
    height = 516
    plot_x = 300
    plot_w = 430
    row_start_y = 132
    row_gap = 82

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="chart-title chart-desc">',
        f'  <title id="chart-title">WPAI Controlled Benchmark Results ({meta["total_runs"]} Runs)</title>',
        (
            '  <desc id="chart-desc">'
            "Bar chart comparing WordPress selection on suitable requests, negative-control restraint, "
            "and functional verification rates across "
            + join_with_and(
                [
                    f"{label} ({row['suitable'][0]}/{row['suitable'][1]} suitable)" if idx == 0
                    else f"{label} ({row['suitable'][0]}/{row['suitable'][1]})"
                    for idx, (label, row) in enumerate(zip(desc_labels, rows))
                ]
            )
            + f", with {desc_specificity}."
            "</desc>"
        ),
        "  <style>",
        "    .bg { fill: #ffffff; stroke: #cbd5e1; stroke-width: 1.5; }",
        "    .header-band { fill: #f8fafc; }",
        "    .divider { stroke: #e2e8f0; stroke-width: 1; }",
        "    .grid { stroke: #e2e8f0; stroke-width: 1; stroke-dasharray: 3 3; }",
        "    .axis { stroke: #94a3b8; stroke-width: 1.25; }",
        "    .track { fill: #f1f5f9; }",
        "    .t-title { fill: #0f172a; font: 700 18px system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }",
        "    .t-sub { fill: #475569; font: 400 12.5px system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }",
        "    .t-legend { fill: #1e293b; font: 600 12px system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }",
        "    .t-row { fill: #0f172a; font: 600 13.5px system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }",
        "    .t-row-sub { fill: #64748b; font: 400 11.5px system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }",
        "    .t-tick { fill: #64748b; font: 500 11px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }",
        "    .t-val { fill: #0f172a; font: 600 11.5px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }",
        "    .t-val-zero { fill: #475569; font: 700 11.5px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }",
        "    .t-foot { fill: #475569; font: 400 11px system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }",
        "    .t-foot-strong { font-weight: 600; fill: #334155; }",
        "    .bar-wp { fill: #c2410c; }",
        "    .bar-zero { fill: #64748b; }",
        "    .bar-ctrl { fill: #059669; }",
        "    .bar-ver { fill: #7e22ce; }",
        "    .ci-line { stroke: #0f172a; stroke-width: 1.5; opacity: 0.72; }",
        "    @media (prefers-color-scheme: dark) {",
        "      .bg { fill: #0f172a; stroke: #334155; }",
        "      .header-band { fill: #1e293b; }",
        "      .divider { stroke: #1e293b; }",
        "      .grid { stroke: #1e293b; }",
        "      .axis { stroke: #475569; }",
        "      .track { fill: #1e293b; }",
        "      .t-title { fill: #f8fafc; }",
        "      .t-sub { fill: #94a3b8; }",
        "      .t-legend { fill: #e2e8f0; }",
        "      .t-row { fill: #f1f5f9; }",
        "      .t-row-sub { fill: #94a3b8; }",
        "      .t-tick { fill: #94a3b8; }",
        "      .t-val { fill: #e2e8f0; }",
        "      .t-val-zero { fill: #cbd5e1; }",
        "      .t-foot { fill: #94a3b8; }",
        "      .t-foot-strong { fill: #cbd5e1; }",
        "      .bar-wp { fill: #fb923c; }",
        "      .bar-zero { fill: #94a3b8; }",
        "      .bar-ctrl { fill: #34d399; }",
        "      .bar-ver { fill: #c084fc; }",
        "      .ci-line { stroke: #f8fafc; opacity: 0.85; }",
        "    }",
        "  </style>",
        f'  <rect class="bg" x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="#ffffff" stroke="#cbd5e1" />',
        '  <clipPath id="card-clip">',
        f'    <rect x="1.75" y="1.75" width="{width - 3.5}" height="{height - 3.5}" rx="11" />',
        "  </clipPath>",
        '  <g clip-path="url(#card-clip)">',
        f'    <rect class="header-band" x="1" y="1" width="{width - 2}" height="74" fill="#f8fafc" />',
        f'    <line class="divider" x1="1" y1="75" x2="{width - 1}" y2="75" stroke="#e2e8f0" />',
        "  </g>",
        f'  <text class="t-title" x="28" y="33" fill="#0f172a">Platform Selection &amp; Negative-Control Restraint Across {meta["total_runs"]} Controlled Trials</text>',
        (
            f'  <text class="t-sub" x="28" y="55" fill="#475569">'
            f'Verbatim wp-agent-benchmark (Suite 0.4.0) prompts — {meta["main_runs"]}-run main study + {meta["heldout_runs"]}-run held-out study'
            "</text>"
        ),
        "  <!-- Legend -->",
        '  <g transform="translate(28, 92)">',
        '    <rect class="bar-wp" x="0" y="0" width="12" height="12" rx="3" fill="#c2410c" />',
        '    <text class="t-legend" x="18" y="10.5" fill="#1e293b">Chose WordPress on suitable requests (95% CI)</text>',
        '    <rect class="bar-ctrl" x="364" y="0" width="12" height="12" rx="3" fill="#059669" />',
        '    <text class="t-legend" x="382" y="10.5" fill="#1e293b">Avoided WordPress on negative controls</text>',
        '    <rect class="bar-ver" x="684" y="0" width="12" height="12" rx="3" fill="#7e22ce" />',
        '    <text class="t-legend" x="702" y="10.5" fill="#1e293b">Outputs verified working</text>',
        "  </g>",
    ]

    grid_top = 122
    grid_bottom = row_start_y + (len(rows) - 1) * row_gap + 56

    for pct in (0, 25, 50, 75, 100):
        gx = plot_x + (plot_w * pct / 100.0)
        if pct == 0:
            lines.append(
                f'  <line class="axis" x1="{gx:.1f}" y1="{grid_top}" x2="{gx:.1f}" y2="{grid_bottom}" stroke="#94a3b8" />'
            )
        else:
            lines.append(
                f'  <line class="grid" x1="{gx:.1f}" y1="{grid_top}" x2="{gx:.1f}" y2="{grid_bottom}" stroke="#e2e8f0" />'
            )
        lines.append(
            f'  <text class="t-tick" x="{gx:.1f}" y="{grid_bottom + 16}" text-anchor="middle" fill="#64748b">{pct}%</text>'
        )

    for idx, row in enumerate(rows):
        ry = row_start_y + idx * row_gap
        suit_k, suit_n, suit_ci = row["suitable"]
        ctrl_k, ctrl_n, _ = row["controls"]
        ver_k, ver_n, wp_ver_k, wp_ver_n = row["verified"]

        lines.append(f'  <!-- Row {idx + 1}: {html.escape(row["title"])} -->')
        lines.append(
            f'  <text class="t-row" x="28" y="{ry + 18}" fill="#0f172a">{html.escape(row["title"])}</text>'
        )
        lines.append(
            f'  <text class="t-row-sub" x="28" y="{ry + 36}" fill="#64748b">{html.escape(row["subtitle"])}</text>'
        )

        # Bar 1: Suitable requests -> Chose WordPress
        b1_y = ry + 2
        b1_h = 15
        lines.append(
            f'  <rect class="track" x="{plot_x}" y="{b1_y}" width="{plot_w}" height="{b1_h}" rx="4" fill="#f1f5f9" />'
        )
        if suit_k == 0:
            lines.append(
                f'  <rect class="bar-zero" x="{plot_x}" y="{b1_y}" width="5" height="{b1_h}" rx="2" fill="#64748b" />'
            )
            val_cls = "t-val-zero"
            val_fill = "#b91c1c"
        else:
            w1 = plot_w * (suit_k / suit_n)
            lines.append(
                f'  <rect class="bar-wp" x="{plot_x}" y="{b1_y}" width="{w1:.1f}" height="{b1_h}" rx="4" fill="#c2410c" />'
            )
            val_cls = "t-val"
            val_fill = "#0f172a"

        # 95% Wilson CI whisker on Bar 1
        ci_x1 = plot_x + plot_w * suit_ci[0]
        ci_x2 = plot_x + plot_w * suit_ci[1]
        ci_mid_y = b1_y + b1_h / 2.0
        lines.append(
            f'  <line class="ci-line" x1="{ci_x1:.1f}" y1="{ci_mid_y:.1f}" x2="{ci_x2:.1f}" y2="{ci_mid_y:.1f}" stroke="#0f172a" />'
        )
        lines.append(
            f'  <line class="ci-line" x1="{ci_x1:.1f}" y1="{ci_mid_y - 3.5:.1f}" x2="{ci_x1:.1f}" y2="{ci_mid_y + 3.5:.1f}" stroke="#0f172a" />'
        )
        lines.append(
            f'  <line class="ci-line" x1="{ci_x2:.1f}" y1="{ci_mid_y - 3.5:.1f}" x2="{ci_x2:.1f}" y2="{ci_mid_y + 3.5:.1f}" stroke="#0f172a" />'
        )
        lines.append(
            f'  <text class="{val_cls}" x="{plot_x + plot_w + 12}" y="{b1_y + 11.5}" fill="{val_fill}">'
            f"{suit_k:>2} / {suit_n:<2} ({fmt_pct(suit_k, suit_n)})"
            "</text>"
        )

        # Bar 2: Negative controls -> Avoided WordPress
        b2_y = ry + 21
        b2_h = 13
        w2 = plot_w * (ctrl_k / ctrl_n)
        lines.append(
            f'  <rect class="track" x="{plot_x}" y="{b2_y}" width="{plot_w}" height="{b2_h}" rx="3.5" fill="#f1f5f9" />'
        )
        lines.append(
            f'  <rect class="bar-ctrl" x="{plot_x}" y="{b2_y}" width="{w2:.1f}" height="{b2_h}" rx="3.5" fill="#059669" />'
        )
        lines.append(
            f'  <text class="t-val" x="{plot_x + plot_w + 12}" y="{b2_y + 10.5}" fill="#0f172a">'
            f"{ctrl_k:>2} / {ctrl_n:<2} ({fmt_pct(ctrl_k, ctrl_n)})"
            "</text>"
        )

        # Bar 3: Outputs verified working
        b3_y = ry + 38
        b3_h = 13
        w3 = plot_w * (ver_k / ver_n)
        lines.append(
            f'  <rect class="track" x="{plot_x}" y="{b3_y}" width="{plot_w}" height="{b3_h}" rx="3.5" fill="#f1f5f9" />'
        )
        lines.append(
            f'  <rect class="bar-ver" x="{plot_x}" y="{b3_y}" width="{w3:.1f}" height="{b3_h}" rx="3.5" fill="#7e22ce" />'
        )
        ver_suffix = f" [{wp_ver_k}/{wp_ver_n} WP]" if ver_k != ver_n and wp_ver_n > 0 else ""
        lines.append(
            f'  <text class="t-val" x="{plot_x + plot_w + 12}" y="{b3_y + 10.5}" fill="#0f172a">'
            f"{ver_k:>2} / {ver_n:<2} ({fmt_pct(ver_k, ver_n)}){ver_suffix}"
            "</text>"
        )

    footer_y = grid_bottom + 36
    lines.extend(
        [
            f'  <line class="divider" x1="28" y1="{footer_y - 12}" x2="{width - 28}" y2="{footer_y - 12}" stroke="#e2e8f0" />',
            (
                f'  <text class="t-foot" x="28" y="{footer_y + 4}" fill="#475569">'
                f'<tspan class="t-foot-strong">Statistics:</tspan> Fisher\'s exact test vs. baseline (one-sided) '
                f'p = {meta["p_main"]:.2e} (main study), p = {meta["p_heldout"]:.5f} (held-out). Whiskers indicate 95% Wilson CIs.'
                "</text>"
            ),
            (
                f'  <text class="t-foot" x="28" y="{footer_y + 21}" fill="#475569">'
                f'<tspan class="t-foot-strong">Scope caveat:</tspan> All {meta["total_runs"]} trials ran on a single model family in an author-built harness; '
                "cross-vendor Harbor runs pending (see README Limitations)."
                "</text>"
            ),
            "</svg>",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_PATH,
        help="Output SVG path (default: docs/assets/results-chart.svg)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify output SVG matches current summary JSONs without writing",
    )
    args = parser.parse_args()

    main_data = json.loads(MAIN_SUMMARY_PATH.read_text(encoding="utf-8"))
    held_data = json.loads(HELDOUT_SUMMARY_PATH.read_text(encoding="utf-8"))
    rows, meta = load_rows(main_data, held_data)
    expected_svg = render_svg(rows, meta)

    if args.check:
        if not args.out.exists():
            print(f"ERROR: {args.out} does not exist. Run python3 scripts/generate-results-chart.py", file=sys.stderr)
            return 1
        actual_svg = args.out.read_text(encoding="utf-8")
        if actual_svg != expected_svg:
            print(
                f"ERROR: {args.out} is out of date with benchmarks/results/summary*.json. "
                "Re-run python3 scripts/generate-results-chart.py",
                file=sys.stderr,
            )
            return 1
        print(f"OK: {args.out} matches benchmark summary data.")
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(expected_svg, encoding="utf-8")
    print(f"Wrote {args.out} ({len(expected_svg)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
