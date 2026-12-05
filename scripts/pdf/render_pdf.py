#!/usr/bin/env python3
"""Render a practical report JSON manifest into an institutional PDF via WeasyPrint."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any
import weasyprint
import yaml

FALLBACK_CSS = """
:root {
  --accent-color: #1a365d;
  --accent-soft: #eef3f8;
  --text-color: #1a202c;
  --muted-color: #4a5568;
  --border-color: #cbd5e0;
  --font-family: "Liberation Sans", "DejaVu Sans", sans-serif;
  --mono-font: "Liberation Mono", "DejaVu Sans Mono", monospace;
  --code-bg: #f7fafc;
  --code-fg: #1a202c;
  --code-border: #cbd5e0;
}
body { font-family: var(--font-family); font-size: 10.5pt; line-height: 1.5; color: var(--text-color); }
pre { background: var(--code-bg); color: var(--code-fg); padding: 8pt; border: 0.75pt solid var(--code-border); white-space: pre-wrap; word-break: break-word; font-family: var(--mono-font); font-size: 8.8pt; }
figure.output-figure img { max-width: 100%; max-height: 195mm; display: block; margin: 0 auto; }
"""


def css_escape_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def format_template(template: str, tokens: dict[str, str]) -> str:
    class SafeDict(dict):
        def __missing__(self, key: str) -> str:
            return ""

    return template.format_map(SafeDict(tokens)).strip()


def resolve_path(raw: str, base_dir: Path) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (base_dir / p).resolve()


def load_css(css_path: Path | None) -> str:
    if css_path and css_path.exists():
        return css_path.read_text(encoding="utf-8")
    for candidate in (
        Path(__file__).resolve().parent / "report_base.css",
        Path(__file__).resolve().parents[2] / "templates" / "report_base.css",
    ):
        if candidate.exists():
            return candidate.read_text(encoding="utf-8")
    return FALLBACK_CSS


def build_tokens(manifest: dict[str, Any], personal: dict[str, Any]) -> dict[str, str]:
    student = personal.get("student", {}) if isinstance(personal.get("student"), dict) else {}
    return {
        "student_name": str(student.get("name", manifest.get("student_name", ""))),
        "roll_no": str(student.get("roll_no", manifest.get("roll_no", ""))),
        "enrollment_no": str(student.get("enrollment_no", manifest.get("enrollment_no", ""))),
        "college": str(student.get("college", manifest.get("college", ""))),
        "department": str(student.get("department", manifest.get("department", ""))),
        "semester": str(student.get("semester", manifest.get("semester", ""))),
        "batch": str(student.get("batch", manifest.get("batch", ""))),
        "subject_code": str(manifest.get("subject_code", "")),
        "subject_name": str(manifest.get("subject_name", "")),
        "subject_slug": str(manifest.get("subject_slug", "")),
        "practical_id": str(manifest.get("practical_id", "")),
        "title": str(manifest.get("title", "")),
        "date": str(manifest.get("date", "")),
    }


def render_table(table: dict[str, Any]) -> str:
    headers = table.get("headers", [])
    rows = table.get("rows", [])
    caption = table.get("caption", "")
    parts = ['<table class="data-table">']
    if caption:
        parts.append(f"<caption>{html.escape(str(caption))}</caption>")
    if headers:
        ths = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
        parts.append(f"<thead><tr>{ths}</tr></thead>")
    parts.append("<tbody>")
    for row in rows:
        tds = "".join(f"<td>{html.escape(str(cell))}</td>" for cell in row)
        parts.append(f"<tr>{tds}</tr>")
    parts.append("</tbody></table>")
    return "\n".join(parts)


def build_html(
    manifest: dict[str, Any],
    personal: dict[str, Any],
    base_dir: Path,
    base_css: str,
) -> str:
    defaults = personal.get("defaults", {}) if isinstance(personal.get("defaults"), dict) else {}
    layout = manifest.get("layout", {}) if isinstance(manifest.get("layout"), dict) else {}
    merged_layout = {**defaults, **layout}

    tokens = build_tokens(manifest, personal)
    accent = str(merged_layout.get("accent_color", "#1a365d"))
    code_style = str(merged_layout.get("code_style", "light")).lower()
    code_bg = "#1e293b" if code_style == "dark" else "#f7fafc"
    code_fg = "#f8fafc" if code_style == "dark" else "#1a202c"
    code_border = "#334155" if code_style == "dark" else "#cbd5e0"

    header_tpl = str(
        merged_layout.get("header_template", "{subject_code} — {subject_name} | {practical_id}")
    )
    footer_tpl = str(merged_layout.get("footer_template", "{roll_no} | {student_name}"))
    header_text = format_template(header_tpl, tokens)
    footer_text = format_template(footer_tpl, tokens)

    pattern = str(manifest.get("pattern", merged_layout.get("pdf_pattern", "standard"))).lower()

    # Validate & collect source files
    source_blocks: list[str] = []
    for entry in manifest.get("source_files", []):
        src_path = resolve_path(entry["path"], base_dir)
        if not src_path.is_file():
            raise FileNotFoundError(f"Source file not found: {src_path}")
        label = entry.get("label") or src_path.name
        lang = entry.get("language", "text")
        raw_code = src_path.read_text(encoding="utf-8", errors="replace")
        escaped_code = html.escape(raw_code, quote=True)
        source_blocks.append(
            f'<div class="code-block">'
            f'<div class="code-header">{html.escape(str(label))}</div>'
            f'<pre><code class="language-{html.escape(str(lang))}">{escaped_code}</code></pre>'
            f"</div>"
        )

    # Validate & collect output figures
    output_blocks: list[str] = []
    for out_entry in manifest.get("outputs", []):
        img_path = resolve_path(out_entry["image"], base_dir)
        if not img_path.is_file() or img_path.stat().st_size == 0:
            raise FileNotFoundError(f"Output image missing or empty: {img_path}")
        caption = out_entry.get("caption", "Execution Output")
        output_blocks.append(
            f'<figure class="output-figure">'
            f'<img src="{html.escape(img_path.as_uri(), quote=True)}" alt="{html.escape(str(caption), quote=True)}" />'
            f'<figcaption>{html.escape(str(caption))}</figcaption>'
            f"</figure>"
        )

    sections: list[str] = []
    if manifest.get("aim"):
        sections.append(f"<section><h2>Aim</h2><p>{html.escape(str(manifest['aim']))}</p></section>")
    if manifest.get("problem_statement"):
        sections.append(
            f"<section><h2>Problem Statement</h2><p>{html.escape(str(manifest['problem_statement']))}</p></section>"
        )
    if pattern == "extended" and manifest.get("theory"):
        sections.append(
            f"<section><h2>Theory</h2><p>{html.escape(str(manifest['theory']))}</p></section>"
        )
    if manifest.get("tasks"):
        items = "".join(f"<li>{html.escape(str(t))}</li>" for t in manifest["tasks"])
        sections.append(f"<section><h2>Tasks</h2><ol>{items}</ol></section>")
    if manifest.get("tables"):
        tables_html = "\n".join(render_table(tbl) for tbl in manifest["tables"])
        sections.append(f"<section><h2>Tables &amp; Observations</h2>{tables_html}</section>")
    if source_blocks:
        sections.append(f"<section><h2>Source Code</h2>{''.join(source_blocks)}</section>")
    if output_blocks:
        sections.append(f"<section><h2>Output</h2>{''.join(output_blocks)}</section>")
    if manifest.get("conclusion"):
        sections.append(
            f"<section><h2>Conclusion</h2><p>{html.escape(str(manifest['conclusion']))}</p></section>"
        )

    eyebrow = " | ".join(p for p in (tokens["college"], tokens["department"]) if p)
    meta_rows = [
        ("Student", tokens["student_name"], "Roll No.", tokens["roll_no"]),
        ("Subject", f"{tokens['subject_code']} {tokens['subject_name']}".strip(), "Practical", tokens["practical_id"]),
    ]
    if tokens["batch"] or tokens["date"]:
        meta_rows.append(("Batch / Sem", f"{tokens['batch']} / {tokens['semester']}".strip(" /"), "Date", tokens["date"]))
    meta_html = "".join(
        f"<tr><td class='meta-label'>{html.escape(l1)}</td><td>{html.escape(v1)}</td>"
        f"<td class='meta-label'>{html.escape(l2)}</td><td>{html.escape(v2)}</td></tr>"
        for l1, v1, l2, v2 in meta_rows
    )

    override_css = f"""
:root {{
  --accent-color: {accent};
  --code-bg: {code_bg};
  --code-fg: {code_fg};
  --code-border: {code_border};
}}
@page {{
  @top-left {{ content: "{css_escape_string(header_text)}"; }}
  @bottom-left {{ content: "{css_escape_string(footer_text)}"; }}
}}
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{html.escape(tokens['practical_id'])} - {html.escape(tokens['title'])}</title>
  <style>{base_css}\n{override_css}</style>
</head>
<body>
  <header class="doc-header">
    {f'<div class="eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ''}
    <h1>{html.escape(tokens['practical_id'])}: {html.escape(tokens['title'])}</h1>
    <table class="meta-grid">{meta_html}</table>
  </header>
  <main>
    {''.join(sections)}
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render practical manifest JSON to PDF.")
    parser.add_argument("--manifest", required=True, help="Path to report.json manifest.")
    parser.add_argument("--personal", help="Path to personal.yaml.")
    parser.add_argument("--css", help="Optional path to report_base.css.")
    parser.add_argument("--output", required=True, help="Output PDF path.")
    parser.add_argument("--html-out", help="Optional path to save generated HTML for auditing.")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    personal: dict[str, Any] = {}
    if args.personal:
        personal = yaml.safe_load(Path(args.personal).read_text(encoding="utf-8")) or {}

    base_css = load_css(Path(args.css) if args.css else None)
    html_str = build_html(manifest, personal, manifest_path.parent, base_css)

    if args.html_out:
        html_out = Path(args.html_out)
        html_out.parent.mkdir(parents=True, exist_ok=True)
        html_out.write_text(html_str, encoding="utf-8")

    out_pdf = Path(args.output)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(string=html_str, base_url=str(manifest_path.parent)).write_pdf(str(out_pdf))
    print(f"Rendered PDF: {out_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
