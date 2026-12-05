# Do My Practical

A portable, student-agnostic AI agent skill that completes college lab practicals inside isolated Docker containers, captures verified visual/terminal outputs, compiles clean institutional PDFs, and packages submission-ready `.zip` archives.

Works with **Antigravity** (including Remote Control), **Claude Code**, and **Codex**.

## Prerequisites

- **Docker** (`docker` CLI running locally)
- **Zero host language or PDF dependencies** — compilers, runtimes, Xvfb/Chromium, and WeasyPrint all run inside ephemeral `docker run --rm` containers.

## Quick Start (Copy-Paste Agent Prompt)

Install the skill and start Tier 1 Global Onboarding in one message:

> Install the `do-my-practical` skill from `https://github.com/shlok377/do-my-practical.git` (or clone it and run `./install.sh`), then immediately run Tier 1 Global Onboarding from `references/onboarding.md` to configure my vault, `personal.yaml`, and 1-sample PDF calibration.

## Manual Installation

```bash
git clone https://github.com/shlok377/do-my-practical.git
cd do-my-practical
./install.sh
```

`./install.sh` symlinks the skill into `~/.agents/skills/do-my-practical` (Antigravity & Codex) and `~/.claude/skills/do-my-practical` (Claude Code). You can also target specific runtimes:

```bash
./install.sh --antigravity   # ~/.agents/skills/do-my-practical
./install.sh --codex         # ~/.agents/skills/do-my-practical
./install.sh --claude        # ~/.claude/skills/do-my-practical
./install.sh --all           # default: both ~/.agents/skills and ~/.claude/skills
```

Build the PDF Docker image once:

```bash
docker build -t do-my-practical-pdf:latest ./scripts/pdf
```

## Architecture Summary

- **Vault-Locked Workspace (`~/.config/do-my-practical/pointer.yaml`)**: Points to your `<vault_root>` holding `personal.yaml`, `index.md`, cross-subject `learning/global.md`, per-subject `profile.md` / `learnings.md` / `ledger.md`, ephemeral `work/`, and final `exports/`.
- **Precedence**: `Subject Profile & Learnings > Personal Preferences > Universal Preferences` (synced from `universal_preferences.md` with offline fallback).
- **3 Output Surfaces**: Routes each practical to Pure Page/DOM capture, Xvfb + Chromium window capture (`scripts/capture/Dockerfile`), or Terminal card PNGs (`scripts/pdf/render_terminal.py`).
- **WeasyPrint PDF & Deterministic Audit**: `scripts/pdf/render_pdf.py` HTML-escapes all source files and renders configurable `standard` or `extended` lab reports; `scripts/pdf/audit_pdf.py` verifies text, images, and escaping before an independent review pass.
- **Approval-Gated Export & Purge**: `scripts/package_export.py` bundles only the approved PDF and clean `src/` (stripping `node_modules`, `__pycache__`, `.o`, `.class`, `a.out`, etc.), verifies zip integrity, and purges `work/<subject>/<P_ID>/`.
