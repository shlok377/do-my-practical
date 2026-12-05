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

FALLBACK_CSS = Path(__file__).resolve().parent.joinpath("report_base.css").read_text(encoding="utf-8") if Path(__file__).resolve().parent.joinpath("report_base.css").exists() else """
:root {
  --accent-color: #1a365d;
  --accent-soft: #eef3f8;
  --text-color: #000000;
  --muted-color: #334155;
  --border-color: #cbd5e0;
  --font-family: "Liberation Sans", "DejaVu Sans", sans-serif;
  --mono-font: "Liberation Mono", "DejaVu Sans Mono", monospace;
  --code-bg: transparent;
  --code-fg: #000000;
  --code-border: none;
}
@page {
  size: A4;
  margin: 20mm 16mm 20mm 16mm;
  @top-left { content: var(--header-text, ""); font-family: var(--font-family); font-size: 8.5pt; color: var(--muted-color); }
  @bottom-left { content: var(--footer-text, ""); font-family: var(--font-family); font-size: 8.5pt; color: var(--muted-color); }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font-family: var(--font-family); font-size: 8.5pt; color: var(--muted-color); }
}
* { box-sizing: border-box; }
body { font-family: var(--font-family); font-size: 10.5pt; line-height: 1.5; color: var(--text-color); margin: 0; padding: 0; }
.doc-header { margin-bottom: 14pt; }
.doc-header.minimal { text-align: center; }
.doc-header h1 { font-size: 15pt; line-height: 1.25; color: var(--accent-color); margin: 0 0 8pt 0; }
.doc-header.minimal h1 { text-decoration: underline; text-underline-offset: 3pt; }
.meta-grid { width: 100%; border-collapse: collapse; font-size: 9pt; background: var(--accent-soft); border: 0.75pt solid var(--border-color); }
.meta-grid td { padding: 4pt 8pt; border: 0.5pt solid var(--border-color); }
.meta-grid .meta-label { font-weight: 700; color: var(--accent-color); width: 16%; }
section { margin-bottom: 12pt; }
h2 { font-size: 11.5pt; color: var(--accent-color); margin: 12pt 0 5pt 0; page-break-after: avoid; }
.code-block { margin: 6pt 0 10pt 0; }
.code-block.boxed { border: 0.75pt solid var(--code-border); border-radius: 4pt; overflow: hidden; }
.code-label { font-family: var(--mono-font); font-size: 9pt; font-weight: 700; color: var(--accent-color); margin-bottom: 4pt; }
.code-block.boxed .code-label { background: var(--accent-soft); padding: 4pt 8pt; margin-bottom: 0; border-bottom: 0.75pt solid var(--code-border); }
pre { margin: 0; padding: 2pt 0 6pt 10pt; background: transparent; color: var(--code-fg); font-family: var(--mono-font); font-size: 9pt; line-height: 1.42; white-space: pre-wrap; word-break: break-word; }
.code-block.boxed pre { padding: 8pt 10pt; background: var(--code-bg); }
table.data-table { width: 100%; border-collapse: collapse; margin: 8pt 0 10pt 0; font-size: 9.5pt; page-break-inside: avoid; }
table.data-table th { background: var(--accent-color); color: #ffffff; text-align: left; padding: 5pt 8pt; border: 0.5pt solid var(--accent-color); }
table.data-table td { padding: 4.5pt 8pt; border: 0.5pt solid var(--border-color); }
figure.output-figure { margin: 6pt 0 10pt 0; padding: 2pt 0; text-align: center; page-break-inside: avoid; }
figure.output-figure img { max-width: 100%; max-height: 195mm; display: block; margin: 0 auto; object-fit: contain; }
figure.output-figure figcaption { margin-top: 4pt; font-size: 8.8pt; color: var(--muted-color); }
"""

EMPTY_MARKERS = {"", "na", "n/a", "none", "null", "-", "nil"}


def clean_val(raw: Any) -> str:
    val = str(raw or "").strip()
    return "" if val.lower() in EMPTY_MARKERS else val


def css_escape_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def format_template(template: str, tokens: dict[str, str]) -> str:
    class SafeDict(dict):
        def __missing__(self, key: str) -> str:
            return ""

    return template.format_map(SafeDict(tokens)).strip(" |—-")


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
    raw_roll = clean_val(student.get("roll_no", manifest.get("roll_no", "")))
    raw_enroll = clean_val(student.get("enrollment_no", manifest.get("enrollment_no", "")))
    primary_id = raw_roll or raw_enroll

    return {
        "student_name": clean_val(student.get("name", manifest.get("student_name", ""))),
        "roll_no": primary_id,
        "enrollment_no": raw_enroll or primary_id,
        "student_id": primary_id,
        "college": clean_val(student.get("college", manifest.get("college", ""))),
        "department": clean_val(student.get("department", manifest.get("department", ""))),
        "semester": clean_val(student.get("semester", manifest.get("semester", ""))),
        "batch": clean_val(student.get("batch", manifest.get("batch", ""))),
        "subject_code": clean_val(manifest.get("subject_code", "")),
        "subject_name": clean_val(manifest.get("subject_name", "")),
        "subject_slug": clean_val(manifest.get("subject_slug", "")),
        "practical_id": clean_val(manifest.get("practical_id", "")),
        "title": clean_val(manifest.get("title", "")),
        "date": clean_val(manifest.get("date", "")),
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
    code_style = str(merged_layout.get("code_style", "plain")).lower()
    is_boxed = code_style in {"light", "dark"}
    if code_style == "dark":
        code_bg, code_fg, code_border = "#1e293b", "#f8fafc", "#334155"
    elif code_style == "light":
        code_bg, code_fg, code_border = "#f7fafc", "#1a202c", "#cbd5e0"
    else:
        code_bg, code_fg, code_border = "transparent", "#000000", "none"

    show_meta_grid = bool(merged_layout.get("show_meta_grid", False))
    header_tpl = str(
        merged_layout.get("header_template", "{subject_code} — {subject_name} | {practical_id}")
    )
    footer_tpl = str(merged_layout.get("footer_template", "{student_id} | {student_name}"))
    header_text = format_template(header_tpl, tokens)
    footer_text = format_template(footer_tpl, tokens)

    pattern = str(manifest.get("pattern", merged_layout.get("pdf_pattern", "standard"))).lower()

    source_entries = manifest.get("source_files", [])
    multi_file = len(source_entries) > 1
    source_blocks: list[str] = []
    for entry in source_entries:
        src_path = resolve_path(entry["path"], base_dir)
        if not src_path.is_file():
            raise FileNotFoundError(f"Source file not found: {src_path}")
        label = entry.get("label") or src_path.name
        lang = entry.get("language", "text")
        raw_code = src_path.read_text(encoding="utf-8", errors="replace")
        escaped_code = html.escape(raw_code, quote=True)
        block_cls = "code-block boxed" if is_boxed else "code-block"
        label_html = f'<div class="code-label">{html.escape(str(label))}</div>' if (is_boxed or multi_file) else ""
        source_blocks.append(
            f'<div class="{block_cls}">'
            f"{label_html}"
            f'<pre><code class="language-{html.escape(str(lang))}">{escaped_code}</code></pre>'
            f"</div>"
        )

    output_blocks: list[str] = []
    for out_entry in manifest.get("outputs", []):
        img_path = resolve_path(out_entry["image"], base_dir)
        if not img_path.is_file() or img_path.stat().st_size == 0:
            raise FileNotFoundError(f"Output image missing or empty: {img_path}")
        caption = clean_val(out_entry.get("caption", ""))
        cap_html = f"<figcaption>{html.escape(caption)}</figcaption>" if caption else ""
        output_blocks.append(
            f'<figure class="output-figure">'
            f'<img src="{html.escape(img_path.as_uri(), quote=True)}" alt="{html.escape(caption or "Execution Output", quote=True)}" />'
            f"{cap_html}"
            f"</figure>"
        )

    sections: list[str] = []
    if pattern == "extended" and manifest.get("aim"):
        sections.append(f"<section><h2>Aim :</h2><p>{html.escape(str(manifest['aim']))}</p></section>")
    if manifest.get("problem_statement"):
        sections.append(
            f"<section><h2>Problem Statement :</h2><p>{html.escape(str(manifest['problem_statement']))}</p></section>"
        )
    if pattern == "extended" and manifest.get("theory"):
        sections.append(
            f"<section><h2>Theory :</h2><p>{html.escape(str(manifest['theory']))}</p></section>"
        )
    if pattern == "extended" and manifest.get("tasks"):
        items = "".join(f"<li>{html.escape(str(t))}</li>" for t in manifest["tasks"])
        sections.append(f"<section><h2>Tasks :</h2><ol>{items}</ol></section>")
    if pattern == "extended" and manifest.get("tables"):
        tables_html = "\n".join(render_table(tbl) for tbl in manifest["tables"])
        sections.append(f"<section><h2>Tables &amp; Observations :</h2>{tables_html}</section>")
    if source_blocks:
        sections.append(f"<section><h2>Code :</h2>{''.join(source_blocks)}</section>")
    if output_blocks:
        sections.append(f"<section><h2>Output :</h2>{''.join(output_blocks)}</section>")
    if pattern == "extended" and manifest.get("conclusion"):
        sections.append(
            f"<section><h2>Conclusion :</h2><p>{html.escape(str(manifest['conclusion']))}</p></section>"
        )

    eyebrow = " | ".join(p for p in (tokens["college"], tokens["department"]) if p)
    header_cls = "doc-header" if show_meta_grid else "doc-header minimal"
    title_line = (
        f"Practical No : {tokens['practical_id']}"
        if not tokens["title"]
        else f"{tokens['practical_id']} : {tokens['title']}"
    )

    meta_block = ""
    if show_meta_grid:
        meta_rows = [
            ("Student", tokens["student_name"], "ID", tokens["student_id"]),
            ("Subject", f"{tokens['subject_code']} {tokens['subject_name']}".strip(), "Practical", tokens["practical_id"]),
        ]
        batch_sem = " / ".join(p for p in (tokens["batch"], tokens["semester"]) if p)
        if batch_sem or tokens["date"]:
            meta_rows.append(("Batch / Sem", batch_sem, "Date", tokens["date"]))
        meta_html = "".join(
            f"<tr><td class='meta-label'>{html.escape(l1)}</td><td>{html.escape(v1)}</td>"
            f"<td class='meta-label'>{html.escape(l2)}</td><td>{html.escape(v2)}</td></tr>"
            for l1, v1, l2, v2 in meta_rows
            if v1 or v2
        )
        meta_block = f'<table class="meta-grid">{meta_html}</table>'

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
  <header class="{header_cls}">
    {f'<div class="eyebrow">{html.escape(eyebrow)}</div>' if (show_meta_grid and eyebrow) else ''}
    <h1>{html.escape(title_line)}</h1>
    {meta_block}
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
