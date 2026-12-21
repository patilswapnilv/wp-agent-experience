"""Build an allowlisted, GitHub Pages site."""
import argparse
from html import unescape
from pathlib import Path
from shutil import copyfile

from build_docs import build_docs
from render_site import render
from site_chrome import THEME_BOOT, THEME_TOGGLE, header, share_metadata
import re

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "benchmarks/results/openai-discovery-pilot-2026-12-20"
COMPARISON = ROOT / "benchmarks/results/claude-openai-discovery-comparison-2026-12-20"
PUBLIC_COMPARISON_FILES = ("index.html", "README.md", "protocol.md", "card-results.md", "card-results.html", "attendees-date-1.csv", "attendees-date-2.csv", "guest-attendees-date-1.csv", "guest-attendees-date-2.csv", "guest-booking-verification.json")
FONTS = ("InstrumentSerif-Regular.woff2", "Geist-Variable.woff2", "GeistMono-Variable.woff2",
         "OFL-InstrumentSerif.txt", "OFL-Geist.txt")
PUBLIC_REPORT_FILES = ("index.html", "README.md", "prompts.md", "runs.csv", "runs.jsonl")


def with_site_chrome(document, name):
    """Give hand-written reports the shared chrome and crawler metadata."""
    root = "/".join([".."] * name.count("/"))
    chrome = header(root, "findings")
    site_header = chrome[chrome.index("<header"):chrome.index("</header>") + len("</header>")]
    document = re.sub(r'<header class="site-header">.*?</header>', lambda _: site_header, document, count=1, flags=re.S)
    canonical = name[:-len("index.html")] if name.endswith("index.html") else name
    title_match = re.search(r"<title>(.*?)</title>", document, re.S)
    desc_match = re.search(r'<meta name="description" content="([^"]+)"', document)
    if not title_match or not desc_match:
        raise ValueError(f"Report is missing a title or description: {name}")
    social = share_metadata(unescape(title_match[1]), unescape(desc_match[1]), canonical, "article")
    document = document.replace("</head>", f"{social}{THEME_BOOT}</head>", 1)
    return document.replace("</body>", f"{THEME_TOGGLE}</body>", 1)


def build(output):
    outputs = {
        "assets/research.css": ROOT / "site/research.css",
        "data/metrics.json": ROOT / "site/data/metrics.json",
        "favicon.svg": ROOT / "site/social/favicon.svg",
        "favicon-32x32.png": ROOT / "site/social/favicon-32x32.png",
        "apple-touch-icon.png": ROOT / "site/social/apple-touch-icon.png",
        "site.webmanifest": ROOT / "site/social/site.webmanifest",
        "assets/social/wpai-share.png": ROOT / "site/social/wpai-share.png",
        "assets/social/icon-192.png": ROOT / "site/social/icon-192.png",
        "assets/social/icon-512.png": ROOT / "site/social/icon-512.png",
    }
    for font in FONTS:
        outputs[f"assets/fonts/{font}"] = ROOT / "site/fonts" / font
    for name in PUBLIC_REPORT_FILES:
        outputs[f"benchmarks/openai-discovery-pilot/{name}"] = PILOT / name
    for name in PUBLIC_COMPARISON_FILES:
        outputs[f"benchmarks/claude-openai-discovery-comparison/{name}"] = COMPARISON / name
    for source in outputs.values():
        if not source.is_file() or source.is_symlink():
            raise ValueError(f"Missing or invalid public input: {source}")
    output.mkdir(parents=True, exist_ok=False)
    for name, source in outputs.items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source == COMPARISON / "README.md":
            # Preserve repository-relative links in Git; rewrite for the published layout.
            document = source.read_text(encoding="utf-8")
            target.write_text(
                document.replace(
                    "(../openai-discovery-pilot-2026-12-20/README.md)",
                    "(../openai-discovery-pilot/README.md)",
                ),
                encoding="utf-8",
            )
        elif source.suffix == ".html" and source.parent in (PILOT, COMPARISON):
            target.write_text(with_site_chrome(source.read_text(encoding="utf-8"), name), encoding="utf-8")
        else:
            copyfile(source, target)
    render(output)
    build_docs(ROOT, output)
    (output / "CNAME").write_text("wpai.swapnilpatil.in\n", encoding="utf-8")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Fresh output directory")
    build(parser.parse_args().output)
