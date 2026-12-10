#!/usr/bin/env python3
"""Context-aware repository sanitizer with dry-run preview, memory preservation option, and stack .gitignore."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any

SCRATCH_DIRS = {
    ".btb",
    ".archify",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}

SCRATCH_FILE_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
SCRATCH_SUFFIXES = (".log", ".tmp", ".bak", ".pyc", ".pyo")

BASE_GITIGNORE = [
    ".env",
    ".env.*",
    "!.env.example",
    "!.env.template",
    ".DS_Store",
    "Thumbs.db",
    "*.log",
    "*.tmp",
    ".btb/",
    ".archify/",
]

STACK_GITIGNORE: dict[str, list[str]] = {
    "node": ["node_modules/", "dist/", "build/", ".next/", ".nuxt/", "coverage/"],
    "python": ["__pycache__/", "*.py[cod]", ".venv/", "venv/", ".pytest_cache/", ".ruff_cache/", "dist/", "*.egg-info/"],
    "rust": ["target/"],
    "go": ["bin/", "coverage.out"],
}


def detect_stacks(workspace: Path) -> list[str]:
    """Detect project stacks from real workspace markers."""
    stacks: list[str] = []
    if (workspace / "package.json").is_file():
        stacks.append("node")
    if any((workspace / m).is_file() for m in ("pyproject.toml", "requirements.txt", "setup.py")):
        stacks.append("python")
    if (workspace / "Cargo.toml").is_file():
        stacks.append("rust")
    if (workspace / "go.mod").is_file():
        stacks.append("go")
    return stacks


def find_cleanup_targets(workspace: Path, keep_memory: bool = False) -> tuple[list[Path], list[Path]]:
    """Find scratch directories and files while preserving docs/, assets/, and optional BTB memory."""
    dirs_to_remove: list[Path] = []
    files_to_remove: list[Path] = []

    for root_name in SCRATCH_DIRS:
        if keep_memory and root_name == ".btb":
            continue
        candidate = workspace / root_name
        if candidate.is_dir():
            dirs_to_remove.append(candidate)

    if keep_memory and (workspace / ".btb").is_dir():
        hook_state = workspace / ".btb" / ".hook_state.json"
        if hook_state.is_file():
            files_to_remove.append(hook_state)

    for path in workspace.rglob("*"):
        if ".git" in path.parts or "node_modules" in path.parts or ".venv" in path.parts:
            continue
        if any(parent in dirs_to_remove for parent in path.parents):
            continue
        if path.is_dir() and path.name in SCRATCH_DIRS and not (keep_memory and path.name == ".btb"):
            if path not in dirs_to_remove:
                dirs_to_remove.append(path)
        elif path.is_file():
            if path.name in SCRATCH_FILE_NAMES or path.suffix.lower() in SCRATCH_SUFFIXES:
                files_to_remove.append(path)

    for rel_agent_dir in (".agents/agents", ".claude/agents", ".codex/agents"):
        agent_dir = workspace / rel_agent_dir
        if agent_dir.is_dir():
            for f in agent_dir.glob("btb-*"):
                if f.is_file():
                    files_to_remove.append(f)

    return sorted(set(dirs_to_remove)), sorted(set(files_to_remove))


def compute_gitignore_additions(workspace: Path, stacks: list[str]) -> list[str]:
    """Compute missing .gitignore lines without clobbering existing entries."""
    desired = list(BASE_GITIGNORE)
    for stack in stacks:
        desired.extend(STACK_GITIGNORE.get(stack, []))

    gitignore = workspace / ".gitignore"
    existing = set()
    if gitignore.is_file():
        existing = {line.strip() for line in gitignore.read_text(encoding="utf-8", errors="ignore").splitlines()}

    additions: list[str] = []
    for entry in desired:
        if entry not in existing and entry not in additions:
            additions.append(entry)
    return additions


def sanitize_workspace(workspace: Path, apply: bool, keep_memory: bool = False) -> dict[str, Any]:
    stacks = detect_stacks(workspace)
    dirs_to_remove, files_to_remove = find_cleanup_targets(workspace, keep_memory=keep_memory)
    gitignore_additions = compute_gitignore_additions(workspace, stacks)

    if apply:
        for fpath in files_to_remove:
            if fpath.exists():
                fpath.unlink()
        for dpath in dirs_to_remove:
            if dpath.exists():
                shutil.rmtree(dpath)
        if gitignore_additions:
            gitignore = workspace / ".gitignore"
            prefix = ""
            if gitignore.is_file():
                current = gitignore.read_text(encoding="utf-8", errors="ignore")
                prefix = current if current.endswith("\n") or not current else current + "\n"
            gitignore.write_text(prefix + "\n".join(gitignore_additions) + "\n", encoding="utf-8")

    return {
        "workspace": str(workspace),
        "mode": "apply" if apply else "dry_run",
        "keep_memory": keep_memory,
        "detected_stacks": stacks,
        "remove_dirs": [p.relative_to(workspace).as_posix() for p in dirs_to_remove],
        "remove_files": [p.relative_to(workspace).as_posix() for p in files_to_remove],
        "gitignore_additions": gitignore_additions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Context-aware repository sanitizer.")
    parser.add_argument("--workspace", default=".", help="Workspace root to sanitize.")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--dry-run", action="store_true", help="Preview changes only (default).")
    mode_group.add_argument("--apply", action="store_true", help="Delete scratch targets and update .gitignore.")
    parser.add_argument("--keep-memory", action="store_true", help="Preserve .btb/ state & facts while cleaning logs/temp workers.")
    parser.add_argument("--json", action="store_true", help="Output JSON manifest.")
    args = parser.parse_args()

    result = sanitize_workspace(Path(args.workspace).resolve(), apply=bool(args.apply), keep_memory=bool(args.keep_memory))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"BTB Sanitize ({result['mode']}): stacks={result['detected_stacks'] or ['generic']}")
        print(f"  Dirs to remove ({len(result['remove_dirs'])}): {result['remove_dirs']}")
        print(f"  Files to remove ({len(result['remove_files'])}): {result['remove_files']}")
        print(f"  .gitignore additions ({len(result['gitignore_additions'])}): {result['gitignore_additions']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
