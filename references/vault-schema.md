# Vault Schema & State Management

All persistent state and active practical work live inside `<vault_root>`, resolved via `~/.config/do-my-practical/pointer.yaml`.

## Directory Tree

```text
~/.config/do-my-practical/
└── pointer.yaml                        # Points to vault_root

<vault_root>/
├── index.md                            # Subject directory + quick status summary
├── personal.yaml                       # Student identity + global layout defaults
├── learning/
│   ├── global.md                       # Cross-subject rules (<= 15 terse lines)
│   └── subjects/
│       └── <subject_slug>/
│           ├── profile.md              # Subject metadata, runtime, portal URL, layout overrides
│           ├── learnings.md            # Subject-specific rules (<= 15 terse lines)
│           └── ledger.md               # Practical lifecycle state table
├── work/
│   └── <subject_slug>/
│       └── <P_ID>/                     # Ephemeral workspace; purged on export approval
│           ├── inputs/                 # Prompt text, instructor comments, attachments
│           ├── src/                    # Clean deliverable source files
│           ├── outputs/                # Raw stdout.txt + captured/rendered PNGs
│           ├── report.json             # Manifest consumed by render_pdf.py
│           ├── report.html             # Generated HTML for audit_pdf.py
│           └── <ExportName>.pdf        # Candidate PDF awaiting student approval
└── exports/
    └── <subject_slug>/
        └── <Roll>_<Subj>_<P_ID>.zip    # Final archived deliverable (PDF + clean src/)
```

## Pointer & Personal Config
- `pointer.yaml`: `vault_root: ~/Documents/PracticalsVault` (expand `~` before running file or Docker volume commands).
- `personal.yaml`: Follows `templates/personal.example.yaml`.

## `index.md` Format
Keep `index.md` compact so Step 3 reads only one index file plus the active subject:
```markdown
# Practicals Vault Index

| Subject Slug | Code | Name | Runtime | Profile |
| :--- | :--- | :--- | :--- | :--- |
| web | ET25BTCO001 | Web Technology | node:20-slim | [profile](learning/subjects/web/profile.md) |
```

## `ledger.md` State Machine
Each practical row tracks one state:
- `pending`: Acquired prompt; execution not yet complete.
- `in_progress`: Implementing or testing inside `work/<subject_slug>/<P_ID>/`.
- `ready_for_approval`: Audited PDF generated and presented to the student.
- `approved`: Student approved PDF; `.zip` exported and `work/` purged.

Before starting `<P_ID>`, check `ledger.md`. If `<P_ID>` is already `approved`, inform the student and confirm whether they want a revision or re-export before overwriting.

## Learning Compaction Rules
- Write every learned preference or mistake prevention as one imperative line:
  `- [2026-12-05] Include a Truth Table section before Source Code for logic-gate practicals.`
- Route cross-subject styling/workflow rules to `learning/global.md` and course-specific rules to `learning/subjects/<subject_slug>/learnings.md`.
- Whenever a learnings file exceeds **15 rules**, compact it immediately: merge duplicates, replace superseded rules, and preserve only active constraints (<= 15 lines).
