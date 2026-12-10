#!/usr/bin/env python3
"""Record real wpai quickstart execution and render docs/assets/quickstart.gif.

Runs the real built CLI (packages/wpai-cli/dist/cli.js) in an isolated temp
directory so every line of output (WordPress/PHP version, verify duration,
check results, and contested-fit rationale) comes from actual execution.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import tempfile
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[1]
CLI_JS = REPO_ROOT / "packages" / "wpai-cli" / "dist" / "cli.js"
DEFAULT_OUT = REPO_ROOT / "docs" / "assets" / "quickstart.gif"

FONT_REG_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]
FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
]

# Palette (clean high-contrast Slate/Dracula terminal — zero dithering needed)
BG_OUTER = (15, 23, 42)        # #0f172a
BG_TERM = (17, 24, 39)         # #111827
BG_HEADER = (30, 41, 59)       # #1e293b
BORDER = (51, 65, 85)          # #334155
DOT_RED = (239, 68, 68)
DOT_YELLOW = (245, 158, 11)
DOT_GREEN = (34, 197, 94)

FG_DEFAULT = (226, 232, 240)   # #e2e8f0
FG_BRIGHT = (248, 250, 252)    # #f8fafc
FG_MUTED = (148, 163, 184)     # #94a3b8
FG_GREEN = (52, 211, 153)      # #34d399
FG_BLUE = (56, 189, 248)       # #38bdf8
FG_AMBER = (251, 191, 36)      # #fbbf24
FG_CURSOR = (56, 189, 248)


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def find_node_bin() -> str:
    nvm_node = Path("/opt/nvm/versions/node")
    if nvm_node.exists():
        v24_dirs = sorted(nvm_node.glob("v24*"))
        if v24_dirs:
            candidate = v24_dirs[-1] / "bin" / "node"
            if candidate.exists():
                return str(candidate)
    return "node"


def run_wpai(node_bin: str, args: list[str], cwd: Path) -> str:
    env = os.environ.copy()
    node_dir = str(Path(node_bin).parent)
    if node_dir and node_dir != ".":
        env["PATH"] = f"{node_dir}:{env.get('PATH', '')}"
    proc = subprocess.run(
        [node_bin, str(CLI_JS), *args],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.replace(str(cwd), ".").strip()


def capture_live_session() -> list[tuple[str, list[str]]]:
    if not CLI_JS.exists():
        raise RuntimeError(f"Built CLI not found at {CLI_JS}. Run `npm run build` first.")

    node_bin = find_node_bin()
    with tempfile.TemporaryDirectory(prefix="wpai-gif-") as tmp:
        work = Path(tmp)
        out1 = run_wpai(node_bin, ["check-fit", "website for my bakery"], work)
        out2 = run_wpai(
            node_bin,
            ["init", "small-business", "--dir", "./my-bakery", "--name", "Sunrise Bakery"],
            work,
        )
        out3 = run_wpai(node_bin, ["verify", "./my-bakery"], work)
        out4 = run_wpai(node_bin, ["check-fit", "docs site for our CLI"], work)

    def compact_lines(raw: str, max_width: int = 96, keep_checks: int = 7) -> list[str]:
        result: list[str] = []
        raw_lines = raw.splitlines()
        pass_lines = [ln for ln in raw_lines if ln.strip().startswith("[PASS]")]
        shown_passes = 0
        omitted_reported = False
        for ln in raw_lines:
            # Trim long `Files:` list neatly to one line so terminal stays scannable
            if ln.startswith("Files: "):
                files = [f.strip() for f in ln[len("Files: ") :].split(",")]
                preview = ", ".join(files[:4])
                result.append(f"Files: {preview}, ... ({len(files)} files total)")
                continue
            if ln.startswith("Next steps:") or ln.startswith("  wpai "):
                continue
            if ln.strip().startswith("[PASS]"):
                # Always keep first 4 and last 3 checks from real output
                idx = pass_lines.index(ln)
                if idx < 4 or idx >= len(pass_lines) - 3:
                    result.append(ln[:max_width])
                    shown_passes += 1
                elif not omitted_reported:
                    hidden = len(pass_lines) - keep_checks
                    if hidden > 0:
                        result.append(f"  ... ({hidden} more live checks passed)")
                    omitted_reported = True
                continue
            if not ln.strip():
                continue
            wrapped = textwrap.wrap(ln, width=max_width, subsequent_indent="  ")
            if len(wrapped) > 2:
                second = wrapped[1]
                if len(second) > max_width - 3:
                    second = second[: max_width - 3].rstrip()
                wrapped = [wrapped[0], second + "..."]
            result.extend(wrapped[:2])
        return result

    return [
        ('npx wpai-cli check-fit "website for my bakery"', compact_lines(out1)),
        ('npx wpai-cli init small-business --dir ./my-bakery --name "Sunrise Bakery"', compact_lines(out2)),
        ("npx wpai-cli verify ./my-bakery", compact_lines(out3)),
        ('npx wpai-cli check-fit "docs site for our CLI"', compact_lines(out4)),
    ]


# Styled line segments: list of (text, color_tuple, is_bold)
StyledLine = list[tuple[str, tuple[int, int, int], bool]]


def style_output_line(line: str) -> StyledLine:
    if line.startswith("Decision: recommended"):
        return [("Decision: ", FG_MUTED, False), ("recommended", FG_GREEN, True), (line[len("Decision: recommended") :], FG_DEFAULT, False)]
    if line.startswith("Decision: contested"):
        return [("Decision: ", FG_MUTED, False), ("contested", FG_AMBER, True), (line[len("Decision: contested") :], FG_DEFAULT, False)]
    if line.startswith("Recommended preset: "):
        return [("Recommended preset: ", FG_MUTED, False), (line[len("Recommended preset: ") :], FG_BLUE, True)]
    if line.startswith("Alternatives to consider: "):
        return [("Alternatives to consider: ", FG_MUTED, False), (line[len("Alternatives to consider: ") :], FG_AMBER, False)]
    if line.startswith("VERIFY PASS"):
        return [("VERIFY PASS", FG_GREEN, True), (line[len("VERIFY PASS") :], FG_BRIGHT, False)]
    if line.strip().startswith("[PASS]"):
        idx = line.index("[PASS]") + len("[PASS]")
        return [(line[:idx], FG_GREEN, True), (line[idx:], FG_DEFAULT, False)]
    if line.strip().startswith("... ("):
        return [(line, FG_MUTED, False)]
    if line.startswith("Initialized WordPress preset"):
        return [(line, FG_GREEN, False)]
    if ":" in line and not line.startswith("  "):
        key, rest = line.split(":", 1)
        if len(key) < 26:
            return [(key + ":", FG_BLUE, False), (rest, FG_DEFAULT, False)]
    return [(line, FG_DEFAULT, False)]


def render_frame(
    lines: list[StyledLine],
    font_reg: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    font_bold: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    font_title: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    show_cursor: bool = False,
) -> Image.Image:
    width, height = 920, 560
    img = Image.new("RGB", (width, height), BG_OUTER)
    draw = ImageDraw.Draw(img)

    # Terminal window container
    pad = 14
    x0, y0, x1, y1 = pad, pad, width - pad, height - pad
    draw.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=BG_TERM, outline=BORDER, width=2)

    # Header bar
    hdr_h = 38
    draw.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + hdr_h], radius=11, fill=BG_HEADER)
    draw.rectangle([x0 + 1, y0 + hdr_h - 11, x1 - 1, y0 + hdr_h], fill=BG_HEADER)
    draw.line([(x0 + 1, y0 + hdr_h), (x1 - 1, y0 + hdr_h)], fill=BORDER, width=1)

    # Window traffic lights
    cy = y0 + hdr_h // 2
    for i, col in enumerate((DOT_RED, DOT_YELLOW, DOT_GREEN)):
        cx = x0 + 22 + i * 20
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=col)

    title = "wpai-cli — WordPress Playground (WASM PHP 8.3 + SQLite · zero Docker/MySQL)"
    tw = draw.textlength(title, font=font_title)
    draw.text(((width - tw) / 2, y0 + 11), title, fill=FG_MUTED, font=font_title)

    # Terminal content lines
    tx_start = x0 + 20
    ty = y0 + hdr_h + 14
    line_h = 19
    max_visible_lines = (y1 - 16 - ty) // line_h
    visible = lines[-max_visible_lines:]

    last_x = tx_start
    last_y = ty
    for row_idx, segs in enumerate(visible):
        cx = tx_start
        ry = ty + row_idx * line_h
        for text, color, is_bold in segs:
            fnt = font_bold if is_bold else font_reg
            draw.text((cx, ry), text, fill=color, font=fnt)
            cx += int(draw.textlength(text, font=fnt))
        last_x = cx
        last_y = ry

    if show_cursor:
        if not visible:
            last_x, last_y = tx_start, ty
        draw.rectangle([last_x + 2, last_y + 2, last_x + 10, last_y + 16], fill=FG_CURSOR)

    return img


def build_animation(session: list[tuple[str, list[str]]], out_path: Path) -> None:
    font_reg = load_font(FONT_REG_CANDIDATES, 13)
    font_bold = load_font(FONT_BOLD_CANDIDATES, 13)
    font_title = load_font(FONT_REG_CANDIDATES, 12)

    raw_frames: list[Image.Image] = []
    durations_ms: list[int] = []

    history: list[StyledLine] = []

    def add_frame(extra_lines: list[StyledLine], duration: int, cursor: bool = False) -> None:
        raw_frames.append(render_frame(history + extra_lines, font_reg, font_bold, font_title, show_cursor=cursor))
        durations_ms.append(duration)

    for step_idx, (cmd, out_lines) in enumerate(session):
        if step_idx > 0:
            history.append([("", FG_DEFAULT, False)])

        # Type command in smooth chunks (keeps frame count lean & crisp)
        step = 5
        for pos in range(step, len(cmd) + step, step):
            typed = cmd[: min(pos, len(cmd))]
            prompt_line: StyledLine = [("$ ", FG_GREEN, True), (typed, FG_BRIGHT, True)]
            add_frame([prompt_line], 65, cursor=True)

        full_prompt: StyledLine = [("$ ", FG_GREEN, True), (cmd, FG_BRIGHT, True)]
        history.append(full_prompt)

        # Brief execution beat (slightly longer for live Playground verify)
        if "verify " in cmd:
            boot_note: StyledLine = [("  Booting WordPress Playground (WASM PHP + SQLite)...", FG_MUTED, False)]
            add_frame([boot_note], 650, cursor=False)
        else:
            add_frame([], 220, cursor=False)

        # Reveal real command output
        styled_out = [style_output_line(ln) for ln in out_lines]
        if len(styled_out) > 6:
            # Two-stage reveal for multi-line verify output
            history.extend(styled_out[:3])
            add_frame([], 260, cursor=False)
            history.extend(styled_out[3:])
        else:
            history.extend(styled_out)

        # Comfortable reading pause per step (longer on final frame)
        pause = 4200 if step_idx == len(session) - 1 else 1650
        add_frame([], pause, cursor=(step_idx == len(session) - 1))

    # Quantize all frames against a shared 128-color octree palette without dithering for exact colors & razor-sharp text
    master = raw_frames[-1].quantize(colors=128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    paletted = [
        frm.quantize(palette=master, dither=Image.Dither.NONE)
        for frm in raw_frames
    ]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    paletted[0].save(
        out_path,
        save_all=True,
        append_images=paletted[1:],
        duration=durations_ms,
        loop=0,
        optimize=True,
    )
    total_s = sum(durations_ms) / 1000.0
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes, {len(paletted)} frames, {total_s:.1f}s)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    session = capture_live_session()
    build_animation(session, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
