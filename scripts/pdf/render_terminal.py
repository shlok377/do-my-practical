#!/usr/bin/env python3
"""Render a plain-text terminal output file into a crisp PNG terminal card."""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

THEMES = {
    "dark": {
        "bg": "#111827",
        "bar": "#1f2937",
        "border": "#374151",
        "fg": "#f3f4f6",
        "title": "#9ca3af",
    },
    "light": {
        "bg": "#f8fafc",
        "bar": "#e2e8f0",
        "border": "#cbd5e1",
        "fg": "#0f172a",
        "title": "#475569",
    },
}

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def wrap_lines(raw_lines: list[str], max_cols: int, max_lines: int) -> list[str]:
    wrapped: list[str] = []
    for raw in raw_lines:
        line = raw.rstrip("\r\n").expandtabs(4)
        if not line:
            wrapped.append("")
            continue
        while len(line) > max_cols:
            wrapped.append(line[:max_cols])
            line = line[max_cols:]
        wrapped.append(line)
    if len(wrapped) > max_lines:
        truncated = len(wrapped) - max_lines
        wrapped = wrapped[:max_lines] + [f"[... truncated {truncated} lines ...]"]
    return wrapped or ["(no output)"]


def render_terminal(
    input_path: Path,
    output_path: Path,
    theme_name: str = "dark",
    title: str = "Terminal Output",
    width: int = 1100,
    font_size: int = 15,
    max_lines: int = 120,
) -> None:
    theme = THEMES.get(theme_name, THEMES["dark"])
    font = load_font(font_size)

    raw_text = input_path.read_text(encoding="utf-8", errors="replace")
    pad_x = 22
    pad_y = 18
    bar_height = 36

    probe = Image.new("RGB", (width, 100))
    probe_draw = ImageDraw.Draw(probe)
    bbox = probe_draw.textbbox((0, 0), "M", font=font)
    char_w = max(1, bbox[2] - bbox[0])
    line_h = max(font_size + 6, (bbox[3] - bbox[1]) + 6)
    max_cols = max(40, (width - 2 * pad_x) // char_w)

    lines = wrap_lines(raw_text.splitlines(), max_cols=max_cols, max_lines=max_lines)
    height = bar_height + 2 * pad_y + len(lines) * line_h

    img = Image.new("RGB", (width, height), color=theme["bg"])
    draw = ImageDraw.Draw(img)

    # Top bar + window controls
    draw.rectangle([0, 0, width - 1, bar_height], fill=theme["bar"])
    draw.line([0, bar_height, width - 1, bar_height], fill=theme["border"], width=1)
    for idx, dot_color in enumerate(("#ef4444", "#f59e0b", "#10b981")):
        cx = 18 + idx * 18
        cy = bar_height // 2
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=dot_color)

    draw.text((82, 9), title, fill=theme["title"], font=font)

    y = bar_height + pad_y
    for line in lines:
        draw.text((pad_x, y), line, fill=theme["fg"], font=font)
        y += line_h

    draw.rectangle([0, 0, width - 1, height - 1], outline=theme["border"], width=2)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")


def main() -> int:
    parser = argparse.ArgumentParser(description="Render text output to a terminal PNG.")
    parser.add_argument("--input", required=True, help="Path to stdout/stderr text file.")
    parser.add_argument("--output", required=True, help="Path to output PNG.")
    parser.add_argument("--theme", choices=["dark", "light"], default="dark")
    parser.add_argument("--title", default="Terminal Output")
    parser.add_argument("--width", type=int, default=1100)
    parser.add_argument("--font-size", type=int, default=15)
    parser.add_argument("--max-lines", type=int, default=120)
    args = parser.parse_args()

    render_terminal(
        input_path=Path(args.input),
        output_path=Path(args.output),
        theme_name=args.theme,
        title=args.title,
        width=args.width,
        font_size=args.font_size,
        max_lines=args.max_lines,
    )
    print(f"Rendered terminal image: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
