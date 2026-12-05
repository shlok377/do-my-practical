# PDF Patterns & Manifest Reference

`scripts/pdf/render_pdf.py` compiles a JSON manifest (`report.json`), `personal.yaml`, and `templates/report_base.css` into an A4 PDF via WeasyPrint.

## Layout Patterns

### `standard`
Focused code-and-output submission:
1. Institutional document header (`eyebrow`, `<P_ID>: <Title>`, 2-column student/subject metadata grid)
2. **Problem Statement** (`problem_statement`)
3. **Source Code** (`source_files` — each file gets a labeled header bar + HTML-escaped `<pre><code>`)
4. **Output** (`outputs` — centered bordered `<figure>` blocks with captions)

### `extended`
Full lab-report structure:
1. Institutional document header + metadata grid
2. **Aim** (`aim`)
3. **Problem Statement** (`problem_statement`)
4. **Theory** (`theory`)
5. **Tasks** (`tasks` — numbered list)
6. **Tables & Observations** (`tables` — truth tables, complexity tables, or comparison matrices)
7. **Source Code** (`source_files`)
8. **Output** (`outputs`)
9. **Conclusion** (`conclusion`)

## `report.json` Schema

```json
{
  "subject_code": "ET25BTCO001",
  "subject_name": "Web Technology",
  "subject_slug": "web",
  "practical_id": "P01",
  "title": "Interactive DOM Events",
  "date": "2026-12-05",
  "pattern": "standard",
  "problem_statement": "Create a page with an interactive button.",
  "aim": "",
  "theory": "",
  "tasks": [],
  "tables": [
    {
      "caption": "Observation Table",
      "headers": ["Input", "Expected", "Observed"],
      "rows": [["Click", "Alert shown", "Alert shown"]]
    }
  ],
  "source_files": [
    {"path": "src/app.html", "label": "app.html", "language": "html"}
  ],
  "outputs": [
    {"image": "outputs/term.png", "caption": "Execution Output", "surface": "terminal"}
  ],
  "conclusion": "",
  "layout": {
    "code_style": "light",
    "accent_color": "#1a365d",
    "header_template": "{subject_code} — {subject_name} | {practical_id}",
    "footer_template": "{roll_no} | {student_name}"
  }
}
```

## Configuration Knobs & Precedence
`report.json["layout"]` > subject `profile.md` > `personal.yaml["defaults"]` > `universal_preferences.md`:
- `accent_color`: Hex color for section bars, metadata labels, and table headers.
- `code_style`: `light` (`#f7fafc` background) or `dark` (`#1e293b` background).
- `header_template` / `footer_template`: Supports `{student_name}`, `{roll_no}`, `{enrollment_no}`, `{college}`, `{department}`, `{semester}`, `{batch}`, `{subject_code}`, `{subject_name}`, `{subject_slug}`, `{practical_id}`, `{title}`, `{date}`.
- `@page` automatically adds `Page X of Y` in `@bottom-right`.

## HTML Escaping Guarantee
`render_pdf.py` passes every text field, table cell, and source file through `html.escape(text, quote=True)`. HTML/XML/JSX tags inside `src/` render literally inside `<pre><code>` and never execute or corrupt document layout.
