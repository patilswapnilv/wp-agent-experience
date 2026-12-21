"""Build an allowlisted, GitHub Pages site."""
import argparse
from pathlib import Path
from shutil import copyfile

from build_docs import build_docs

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "benchmarks/results/openai-discovery-pilot-2026-12-20"
COMPARISON = ROOT / "benchmarks/results/claude-openai-discovery-comparison-2026-12-20"
PUBLIC_COMPARISON_FILES = ("index.html", "README.md", "protocol.md", "card-results.md", "card-results.html", "attendees-date-1.csv", "attendees-date-2.csv", "guest-attendees-date-1.csv", "guest-attendees-date-2.csv", "guest-booking-verification.json")
PUBLIC_REPORT_FILES = ("index.html", "README.md", "prompts.md", "runs.csv", "runs.jsonl")


def build(output):
    outputs = {
        "index.html": ROOT / "site/index.html",
        "assets/research.css": ROOT / "site/research.css",
    }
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
        else:
            copyfile(source, target)
    build_docs(ROOT, output)
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Fresh output directory")
    build(parser.parse_args().output)
