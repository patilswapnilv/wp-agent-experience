"""The published numbers are computed, current and consistent everywhere they appear."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import build_metrics
import generate_findings_svg
import render_site

ROOT = Path(__file__).resolve().parents[1]
METRICS = json.loads((ROOT / "site/data/metrics.json").read_text(encoding="utf-8"))


class MetricsTests(unittest.TestCase):
    def test_metrics_file_is_current(self):
        self.assertEqual(json.loads(json.dumps(build_metrics.build())), METRICS,
                         "run python3 scripts/build_metrics.py")

    def test_intervals_match_the_analysis_summaries(self):
        summary = json.loads((ROOT / "benchmarks/results/summary.json").read_text(encoding="utf-8"))
        for cond in summary["conditions"].values():
            s = cond["suitable"]
            self.assertEqual(build_metrics.wilson(s["wp_selected"], s["total"]),
                             [round(x, 4) for x in s["wilson_95_ci"]])

    def test_fisher_matches_the_research_report(self):
        f = METRICS["guidance"]["fisher_one_sided"]
        self.assertAlmostEqual(f["main_baseline_vs_full"], 2.06e-5, delta=5e-8)
        self.assertAlmostEqual(f["heldout_baseline_vs_full"], 0.00108, delta=5e-6)

    def test_baseline_denominators_are_explicit(self):
        c = METRICS["choose"]
        self.assertEqual((c["completed"], c["builds"]), (197, 193))
        self.assertLessEqual(c["never_weighed"]["k"], c["builds"])
        self.assertEqual(c["named_afterwards"]["n"], c["never_weighed"]["k"])
        self.assertEqual(sum(c["platforms"].values()), c["builds"])

    def test_findings_svg_is_current(self):
        stored = (ROOT / "docs/assets/findings.svg").read_text(encoding="utf-8")
        self.assertEqual(generate_findings_svg.render(METRICS), stored, "run python3 scripts/generate_findings_svg.py")


class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        render_site.render(Path(cls.tmp.name))
        cls.pages = {name: (Path(cls.tmp.name) / name).read_text(encoding="utf-8") for name in render_site.PAGES}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_page_has_chrome_and_canonical(self):
        for name, html in self.pages.items():
            self.assertIn('<link rel="canonical" href="https://wpai.swapnilpatil.in/', html, name)
            self.assertIn('class="theme-toggle"', html, name)
            self.assertNotIn("github.io", html, name)
            # A missing value would render as Python's None in a number slot.
            self.assertNotRegex(html, r">\s*None\s*<|None%|None/|/None", name)

    def test_home_shows_the_computed_numbers(self):
        home, c = self.pages["index.html"], METRICS["choose"]
        a = METRICS["discovery"]["briefs"]["A"]
        for text in (f'of the {c["builds"]} sites', f'{c["never_weighed"]["k"]}/{c["builds"]}',
                     f'{a["shortlisted"]["k"]}/{a["shortlisted"]["n"]}'):
            self.assertIn(text, home)
        # The headline 11/11 carries its own interval, not only the ranked-first one.
        lo, hi = a["shortlisted"]["ci95"]
        self.assertIn(f"{round(lo * 100)}–{round(hi * 100)}%", home)
        self.assertEqual(home.count('<i class="hot"></i>'), c["named_afterwards"]["k"])
        self.assertEqual(home.count("<i></i>") + home.count('<i class="hot"></i>'), c["builds"])

    def test_runs_table_lists_every_run(self):
        runs = self.pages["runs/index.html"]
        self.assertEqual(runs.count("<tr data-study="), METRICS["guidance"]["trials"])

    def test_runs_page_lists_the_follow_ups_separately(self):
        runs = self.pages["runs/index.html"]
        follow = runs.split('id="t4"', 1)[1]
        fu = METRICS["discovery"]["follow_ups"]
        n = sum(v["n"] for key in ("card", "events") for v in fu[key].values())
        self.assertEqual(follow.count("<tr><td>Comparison card</td>") + follow.count("<tr><td>Explicit event requirements</td>"), n)
        k = sum(v["k"] for key in ("card", "events") for v in fu[key].values())
        self.assertEqual(follow.count("<td>Yes</td></tr>"), k)

    def test_theme_label_follows_the_os_when_no_choice_is_stored(self):
        self.assertIn("addEventListener('change'", self.pages["index.html"])

    def test_prompts_page_credits_the_benchmark(self):
        prompts = self.pages["prompts/index.html"]
        self.assertIn("Andy Peatling", prompts)
        self.assertIn("website for my bakery", prompts)


if __name__ == "__main__":
    unittest.main()
