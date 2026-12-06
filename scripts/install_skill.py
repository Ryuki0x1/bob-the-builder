#!/usr/bin/env python3
"""Cross-harness installer for the bob-the-builder skill package."""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_SOURCE = REPO_ROOT / "bob-the-builder"


def resolve_target(target: str, workspace: Path) -> Path:
    home = Path.home()
    mapping = {
        "codex": Path(os.environ.get("CODEX_HOME") or (home / ".codex")) / "skills",
        "antigravity-workspace": workspace / ".agents" / "skills",
        "antigravity-global": home / ".gemini" / "config" / "skills",
        "agents": home / ".agents" / "skills",
        "claude": home / ".claude" / "skills",
        "cursor": home / ".cursor" / "skills",
    }
    return mapping[target] / "bob-the-builder"


def install_skill(dest: Path, use_symlink: bool, dry_run: bool) -> None:
    if not (SKILL_SOURCE / "SKILL.md").is_file():
        raise FileNotFoundError(f"Skill source not found at {SKILL_SOURCE}")

    if dry_run:
        mode = "symlink" if use_symlink else "copy"
        print(f"[DRY-RUN] Would {mode} {SKILL_SOURCE} -> {dest}")
        return

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink() or dest.is_file():
        dest.unlink()
    elif dest.is_dir():
        shutil.rmtree(dest)

    if use_symlink:
        dest.symlink_to(SKILL_SOURCE, target_is_directory=True)
    else:
        shutil.copytree(SKILL_SOURCE, dest)
    print(f"Installed bob-the-builder -> {dest}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install bob-the-builder into an AI agent harness.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--target",
        choices=["codex", "antigravity-workspace", "antigravity-global", "agents", "claude", "cursor"],
        help="Preset harness skill directory.",
    )
    group.add_argument("--dest", help="Explicit destination directory for the bob-the-builder folder.")
    parser.add_argument("--workspace", default=".", help="Workspace path (for antigravity-workspace).")
    parser.add_argument("--symlink", action="store_true", help="Symlink instead of copying.")
    parser.add_argument("--dry-run", action="store_true", help="Preview target path without modifying files.")
    args = parser.parse_args()

    dest = Path(args.dest).expanduser().resolve() if args.dest else resolve_target(args.target, Path(args.workspace).resolve())
    install_skill(dest, use_symlink=args.symlink, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
