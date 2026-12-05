# Universal Preferences — Do My Practical

Student-agnostic defaults applied across all workspaces and subjects unless overridden by `personal.yaml` or `<vault_root>/learning/subjects/<subject_slug>/`.

## Precedence Order
`Subject Profile & Learnings > Personal Preferences > Universal Preferences`

## Core Operating Rules
1. **Workspace Lock**: Store all inputs, source code, captures, reports, and exports strictly inside `<vault_root>`. Keep host project folders and system temp paths untouched.
2. **Docker Hygiene**: Execute every compilation, runtime test, capture, and PDF render inside ephemeral `docker run --rm` containers. Keep the host free of extra language toolchains and PDF libraries.
3. **Verified Real Outputs**: Capture outputs strictly from executing the final code in `src/` against real inputs. Visually inspect every captured PNG before embedding it into the PDF.
4. **Safe Code Escaping**: Render all source files through `scripts/pdf/render_pdf.py` so HTML, XML, and script tags are HTML-escaped and displayed verbatim.
5. **Batched Clarifications**: Group any prompt ambiguities (multi-part practicals, grouped submissions, unclear runtime constraints) into a single concise message.
6. **Approval Before Purge**: Present the audited PDF to the student and wait for explicit approval before creating the export `.zip` and purging `<vault_root>/work/<subject>/<P_ID>/`.
7. **Terse Learnings**: Record each subject-specific user revision or preference correction as a single imperative line in that subject's own folder (`<vault_root>/learning/subjects/<subject_slug>/learnings.md`), and record cross-subject rules in `<vault_root>/learning/global.md`.

## Default Layout Tokens
```yaml
pdf_pattern: standard          # standard | extended
code_style: light              # light | dark
terminal_theme: dark           # dark | light
accent_color: "#1a365d"
header_template: "{subject_code} — {subject_name} | {practical_id}"
footer_template: "{roll_no} | {student_name}"
export_naming: "{roll_no}_{subject_slug}_{practical_id}"
```
