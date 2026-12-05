#!/usr/bin/env python3
"""Package final practical PDF and clean filtered src/ into a verified zip archive."""

from __future__ import annotations

import argparse
import fnmatch
import shutil
import zipfile
from pathlib import Path

EXCLUDED_DIRS = {
    "node_modules",
    "__pycache__",
    ".git",
    ".pytest_cache",
    ".venv",
    "venv",
    "dist",
    "build",
    ".mypy_cache",
}

EXCLUDED_PATTERNS = (
    "*.pyc",
    "*.pyo",
    "*.o",
    "*.obj",
    "*.class",
    "*.out",
    "a.out",
    "*.exe",
    "*.tmp",
    ".DS_Store",
    "Thumbs.db",
)


def is_excluded(rel_path: Path) -> bool:
    if any(part in EXCLUDED_DIRS for part in rel_path.parts):
        return True
    name = rel_path.name
    return any(fnmatch.fnmatch(name, pat) for pat in EXCLUDED_PATTERNS)


def package_export(
    pdf_path: Path,
    src_dir: Path,
    output_zip: Path,
    work_dir: Path | None = None,
    purge: bool = False,
) -> list[str]:
    if not pdf_path.is_file() or pdf_path.stat().st_size == 0:
        raise FileNotFoundError(f"PDF missing or empty: {pdf_path}")
    if not src_dir.is_dir():
        raise NotADirectoryError(f"Source directory not found: {src_dir}")

    output_zip.parent.mkdir(parents=True, exist_ok=True)
    archived: list[str] = []

    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(pdf_path, arcname=pdf_path.name)
        archived.append(pdf_path.name)

        for file_path in sorted(src_dir.rglob("*")):
            if not file_path.is_file():
                continue
            rel = file_path.relative_to(src_dir)
            if is_excluded(rel):
                continue
            arcname = str(Path("src") / rel)
            zf.write(file_path, arcname=arcname)
            archived.append(arcname)

    # Verify archive integrity before any purge
    with zipfile.ZipFile(output_zip, "r") as zf:
        bad_member = zf.testzip()
        if bad_member is not None:
            raise RuntimeError(f"Zip integrity check failed on member: {bad_member}")

    if purge:
        if work_dir is None:
            raise ValueError("--work-dir is required when --purge is specified")
        resolved_work = work_dir.resolve()
        if resolved_work in (Path("/"), Path.home().resolve()):
            raise ValueError(f"Refusing to purge unsafe directory: {resolved_work}")
        if resolved_work.exists():
            shutil.rmtree(resolved_work)

    return archived


def main() -> int:
    parser = argparse.ArgumentParser(description="Package practical PDF + clean src/ into zip.")
    parser.add_argument("--pdf", required=True, help="Path to final approved PDF.")
    parser.add_argument("--src", required=True, help="Path to practical src/ directory.")
    parser.add_argument("--output", required=True, help="Output .zip file path.")
    parser.add_argument("--work-dir", help="Work directory to purge when --purge is set.")
    parser.add_argument("--purge", action="store_true", help="Purge --work-dir after zip verification.")
    args = parser.parse_args()

    archived = package_export(
        pdf_path=Path(args.pdf),
        src_dir=Path(args.src),
        output_zip=Path(args.output),
        work_dir=Path(args.work_dir) if args.work_dir else None,
        purge=args.purge,
    )
    print(f"Exported verified zip: {args.output}")
    for member in archived:
        print(f"  + {member}")
    if args.purge and args.work_dir:
        print(f"Purged work directory: {args.work_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
