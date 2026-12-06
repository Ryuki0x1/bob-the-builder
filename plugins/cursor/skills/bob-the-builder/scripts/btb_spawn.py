#!/usr/bin/env python3
"""Spawn parallel or single headless CLI worker instances across agy, codex, claude, or gemini."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

CLI_CANDIDATES = ("agy", "codex", "claude", "gemini")


def detect_cli(preferred: str) -> tuple[str | None, str | None]:
    """Return (cli_name, binary_path) if available on PATH."""
    order = CLI_CANDIDATES if preferred == "auto" else (preferred,)
    for name in order:
        exe = shutil.which(name)
        if exe:
            return name, exe
    return None, None


def build_cli_command(cli: str, exe: str, prompt: str, out_file: Path, model: str = "") -> list[str]:
    """Construct verified headless CLI invocation for the target agent CLI."""
    if cli == "codex":
        cmd = [exe, "exec", prompt, "--json", "-o", str(out_file)]
        if model:
            cmd.extend(["-m", model])
        return cmd
    if cli == "claude":
        cmd = [exe, "-p", prompt, "--output-format", "json"]
        if model:
            cmd.extend(["--model", model])
        return cmd
    if cli == "agy":
        cmd = [exe, "-p", prompt, "--output-format", "json"]
        if model:
            cmd.extend(["--model", model])
        return cmd
    if cli == "gemini":
        cmd = [exe, "-p", prompt]
        if model:
            cmd.extend(["--model", model])
        return cmd
    raise ValueError(f"Unsupported CLI provider: {cli}")


def run_worker_task(
    workspace: Path,
    cli: str,
    exe: str,
    task: dict[str, Any],
    dry_run: bool,
) -> dict[str, Any]:
    role = str(task.get("role", "worker"))
    stage = str(task.get("stage", "06_engineering"))
    prompt = str(task.get("prompt", "")).strip()
    model = str(task.get("model", "")).strip()

    stage_dir = workspace / ".btb" / stage
    stage_dir.mkdir(parents=True, exist_ok=True)
    out_file = stage_dir / f"worker_{role}.out.txt"
    log_file = stage_dir / f"worker_{role}.log"

    full_prompt = (
        f"Role: {role}. Read .btb/CONSTRAINTS.json and .btb/{stage}/CONTEXT.md first. "
        f"{prompt}"
    )
    cmd = build_cli_command(cli, exe, full_prompt, out_file, model=model)

    if dry_run:
        return {
            "role": role,
            "stage": stage,
            "cli": cli,
            "mode": "dry_run",
            "command": cmd,
            "exit_code": 0,
        }

    proc = subprocess.run(
        cmd,
        cwd=str(workspace),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    log_file.write_text(
        f"COMMAND: {' '.join(cmd)}\nEXIT: {proc.returncode}\n\n--- STDOUT ---\n{proc.stdout}\n\n--- STDERR ---\n{proc.stderr}\n",
        encoding="utf-8",
    )
    if proc.returncode == 0 and not out_file.exists() and proc.stdout.strip():
        out_file.write_text(proc.stdout, encoding="utf-8")

    return {
        "role": role,
        "stage": stage,
        "cli": cli,
        "mode": "executed",
        "exit_code": proc.returncode,
        "log_file": str(log_file.relative_to(workspace).as_posix()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Dispatch multi-instance headless CLI subagent workers.")
    parser.add_argument("--workspace", default=".", help="Workspace root.")
    parser.add_argument("--cli", choices=["auto", "agy", "codex", "claude", "gemini"], default="auto")
    parser.add_argument("--tasks-file", default="", help="JSON file containing a list of {role, stage, prompt, model?}.")
    parser.add_argument("--role", default="", help="Single-task role name (when --tasks-file is omitted).")
    parser.add_argument("--stage", default="06_engineering", help="ICM stage folder inside .btb/.")
    parser.add_argument("--prompt", default="", help="Task prompt for single-task invocation.")
    parser.add_argument("--max-workers", type=int, default=4, help="Maximum concurrent CLI instances.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned commands without executing.")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    cli, exe = detect_cli(args.cli)
    if not cli or not exe:
        if args.dry_run and args.cli != "auto":
            cli, exe = args.cli, args.cli
        else:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": f"No requested CLI binary found on PATH for '--cli {args.cli}'. Install/add to PATH or use in_chat_subagents/sequential mode.",
                    },
                    indent=2,
                )
            )
            return 1

    if args.tasks_file:
        tasks = json.loads(Path(args.tasks_file).read_text(encoding="utf-8"))
    elif args.role and args.prompt:
        tasks = [{"role": args.role, "stage": args.stage, "prompt": args.prompt}]
    else:
        print(json.dumps({"ok": False, "error": "Provide either --tasks-file or both --role and --prompt."}))
        return 1

    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.max_workers)) as pool:
        futures = [pool.submit(run_worker_task, workspace, cli, exe, t, args.dry_run) for t in tasks]
        for fut in concurrent.futures.as_completed(futures):
            results.append(fut.result())

    passed = all(r["exit_code"] == 0 for r in results)
    print(json.dumps({"ok": passed, "cli": cli, "results": results}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
