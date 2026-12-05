# Onboarding Reference

Two-tier setup: **Tier 1 (Global)** initializes the student's vault and baseline style once; **Tier 2 (Subject)** initializes each subject lazily on first use.

## Tier 1: Global Onboarding

Run when `~/.config/do-my-practical/pointer.yaml` is missing or unreadable.

### 1. Gather Baseline Info (One Batched Prompt)
Ask the student in one concise message for:
- **Student metadata**: Full name, Roll number (leave blank if none; never store literal `"NA"`), Enrollment number (optional), College, Department, Semester, Batch.
- **Vault location**: Target `<vault_root>` path (suggest `~/Documents/PracticalsVault`).
- **Default report style**: `pdf_pattern` (`standard` or `extended`), `code_style` (`plain` default, `light`, or `dark`), `show_meta_grid` (`false` default or `true`), `terminal_theme` (`dark` or `light`), and preferred `accent_color` (default `#1a365d`).
- **Optional 1-sample calibration**: Invite them to attach or describe one past practical PDF if they want header/footer/section tokens matched immediately.

### 2. Initialize Pointer & Vault
1. Create `~/.config/do-my-practical/pointer.yaml` using `templates/pointer.example.yaml`:
   ```yaml
   vault_root: <resolved_vault_path>
   ```
2. Create the `<vault_root>` tree (see `references/vault-schema.md`):
   - `<vault_root>/personal.yaml` (from `templates/personal.example.yaml` filled with student responses)
   - `<vault_root>/index.md`
   - `<vault_root>/learning/global.md`
   - `<vault_root>/learning/subjects/`
   - `<vault_root>/work/`
   - `<vault_root>/exports/`

### 3. Build PDF Docker Image
Verify `do-my-practical-pdf:latest` is built from `<skill_dir>/scripts/pdf`:
```bash
docker build -t do-my-practical-pdf:latest "<skill_dir>/scripts/pdf"
```

### 4. 1-Sample PDF Calibration
Generate and present one sample PDF matching `universal_preferences.md` rules before running real practicals:
1. Create a tiny temporary calibration folder inside `<vault_root>/work/_calibration/` with a plain, raw 3-line student script (`sample.py`, no type annotations or filler comments) and `stdout.txt`.
2. Render `term.png` with `render_terminal.py` and `CALIBRATION_SAMPLE.pdf` with `render_pdf.py` + `personal.yaml` using `pattern: "standard"` (`problem_statement`, `source_files`, `outputs` — no invented `aim` or dividers).
3. Present `CALIBRATION_SAMPLE.pdf` to the student and ask for quick sign-off or layout tweaks (accent color, header/footer text, `standard` vs `extended`, `code_style`, `show_meta_grid`).
4. Apply any feedback to `personal.yaml` and `learning/global.md`, then delete `<vault_root>/work/_calibration/`.

**Completion criterion**: `pointer.yaml` exists, `<vault_root>/personal.yaml` and `index.md` are populated, `do-my-practical-pdf:latest` builds cleanly, and the student approves the calibration sample.

---

## Tier 2: Subject Micro-Onboarding

Run lazily when `<vault_root>/learning/subjects/<subject_slug>/` does not exist.

### 1. Gather Subject Details (One Batched Prompt)
Ask in one message for:
- `subject_code`, `subject_name`, `faculty` (optional)
- `portal_url` (Google Classroom / LMS URL, if applicable)
- Primary `runtime` (`python`, `c`, `cpp`, `node`, `php`, `java`, `sqlite`, `web`)
- Any layout overrides (`standard` vs `extended`, custom sections like Aim/Theory/Truth Table/Conclusion) or grouping rules (e.g., whether sub-tasks combine into one PDF).

### 2. Initialize Subject Memory
Create `<vault_root>/learning/subjects/<subject_slug>/`:
- `profile.md` (using `templates/subject_profile.example.md`)
- `learnings.md` (header `# Learnings: <subject_code>`)
- `ledger.md` (table tracking `Practical ID | Title | Status | Export Zip | Updated`)

Register `<subject_slug>` in `<vault_root>/index.md`.

**Completion criterion**: Subject directory contains `profile.md`, `learnings.md`, `ledger.md`, and `index.md` includes the subject row.
