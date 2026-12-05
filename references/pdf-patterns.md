# PDF Patterns & Manifest Reference

`scripts/pdf/render_pdf.py` compiles a JSON manifest (`report.json`), `personal.yaml`, and `templates/report_base.css` into an A4 PDF via WeasyPrint.

## Layout Patterns

### `standard`
Focused code-and-output submission (strictly excludes Aim, Theory, Tasks, Tables, and Conclusion):
1. Centered underlined title (`<P_ID> : <Title>` or `Practical No : <P_ID>`, plus optional `show_meta_grid`)
2. **Problem Statement :** (`problem_statement`)
3. **Code :** (`source_files` — plain unboxed monospace text by default; labeled per file when multiple files exist)
4. **Output :** (`outputs` — centered `<figure>` output images)

### `extended`
Full lab-report structure:
1. Document header (+ optional `show_meta_grid`)
2. **Aim :** (`aim`)
3. **Problem Statement :** (`problem_statement`)
4. **Theory :** (`theory`)
5. **Tasks :** (`tasks` — numbered list)
6. **Tables & Observations :** (`tables` — truth tables, complexity tables, or comparison matrices)
7. **Code :** (`source_files`)
8. **Output :** (`outputs`)
9. **Conclusion :** (`conclusion`)

## `report.json` Schema

```json
{
  "subject_code": "CS301",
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
    "code_style": "plain",
    "show_meta_grid": false,
    "accent_color": "#1a365d",
    "header_template": "{subject_code} — {subject_name} | {practical_id}",
    "footer_template": "{student_id} | {student_name}"
  }
}
```

## Configuration Knobs & Precedence
`report.json["layout"]` > subject `profile.md` > `personal.yaml["defaults"]` > `universal_preferences.md`:
- `accent_color`: Hex color for headings and table headers.
- `code_style`: `plain` (default: unboxed, transparent background, no border), `light` (`#f7fafc` boxed), or `dark` (`#1e293b` boxed).
- `show_meta_grid`: `false` (default minimal centered underlined title) or `true` (2-column metadata table).
- `header_template` / `footer_template`: Supports `{student_name}`, `{student_id}` (auto-falls back from `roll_no` to `enrollment_no` when `roll_no` is blank or `NA`), `{roll_no}`, `{enrollment_no}`, `{college}`, `{department}`, `{semester}`, `{batch}`, `{subject_code}`, `{subject_name}`, `{subject_slug}`, `{practical_id}`, `{title}`, `{date}`.
- `@page` automatically adds `Page X of Y` in `@bottom-right`.

## HTML Escaping Guarantee
`render_pdf.py` passes every text field, table cell, and source file through `html.escape(text, quote=True)`. HTML/XML/JSX tags inside `src/` render literally inside `<pre><code>` and never execute or corrupt document layout.
