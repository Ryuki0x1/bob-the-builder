#!/usr/bin/env python3
"""Manage session handoffs, project state checkpoints, and self-improving lesson folding."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REDACTION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"\bsk-(?:live|proj|ant)-[A-Za-z0-9_-]{12,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bst\.[0-9a-f]{16,}\.[0-9a-f]{16,}\b"), "[REDACTED_INFISICAL_TOKEN]"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
]


def redact_secrets(text: str) -> str:
    """Strip common credential patterns before writing handoff or memory files."""
    out = text
    for pattern, repl in REDACTION_PATTERNS:
        out = pattern.sub(repl, out)
    return out


def resolve_project_root(workspace: Path, project_slug: str = "") -> tuple[Path, str]:
    """Resolve the active BTB project folder (.btb/ or .btb/projects/<slug>/)."""
    btb_dir = workspace / ".btb"
    index_file = btb_dir / "ACTIVE_PROJECTS.json"

    slug = project_slug.strip()
    if index_file.is_file():
        try:
            index = json.loads(index_file.read_text(encoding="utf-8"))
            projects = index.get("projects", {})
            if not slug:
                slug = str(index.get("active_project", "")).strip()
            if slug and slug in projects:
                rel = str(projects[slug].get("path", ".")).strip()
                candidate = (btb_dir / rel).resolve() if rel != "." else btb_dir
                if candidate.is_dir():
                    return candidate, slug
        except (OSError, ValueError):
            pass

    if slug and (btb_dir / "projects" / slug).is_dir():
        return btb_dir / "projects" / slug, slug
    return btb_dir, slug or workspace.name


def checkpoint_handoff(
    workspace: Path,
    project_slug: str = "",
    phase: int | None = None,
    status: str = "",
    summary: str = "",
    next_action: str = "",
    decisions: list[str] | None = None,
    open_questions: list[str] | None = None,
    suggested_skills: list[str] | None = None,
    touched_files: list[str] | None = None,
) -> dict[str, Any]:
    """Update STATE.json, ACTIVE_PROJECTS.json, and emit a concise (<2KB) secret-redacted HANDOFF.md."""
    project_root, slug = resolve_project_root(workspace, project_slug)
    project_root.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()

    state_file = project_root / "STATE.json"
    state: dict[str, Any] = {
        "project_slug": slug,
        "project_name": slug,
        "archetype": "web_app_or_saas",
        "current_phase": 0,
        "status": "active",
        "active_brains": [],
        "locked_decisions": [],
        "open_questions": [],
        "suggested_skills": [],
        "touched_files": [],
        "next_action": "",
        "updated_at": now,
    }
    if state_file.is_file():
        try:
            loaded = json.loads(state_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                state.update(loaded)
        except (OSError, ValueError):
            pass

    constraints_file = project_root / "CONSTRAINTS.json"
    if constraints_file.is_file():
        try:
            c = json.loads(constraints_file.read_text(encoding="utf-8"))
            state["project_name"] = c.get("project_name", state["project_name"])
            exec_plan = c.get("execution_plan", {})
            state["archetype"] = exec_plan.get("project_archetype", state["archetype"])
            if exec_plan.get("active_brains"):
                state["active_brains"] = exec_plan["active_brains"]
        except (OSError, ValueError):
            pass

    if phase is not None:
        state["current_phase"] = phase
    if status.strip():
        state["status"] = status.strip()
    if summary.strip():
        state["last_summary"] = redact_secrets(summary.strip())
    if next_action.strip():
        state["next_action"] = redact_secrets(next_action.strip())
    if decisions:
        merged = list(dict.fromkeys([*state.get("locked_decisions", []), *(redact_secrets(d) for d in decisions)]))
        state["locked_decisions"] = merged[-12:]
    if open_questions is not None:
        state["open_questions"] = [redact_secrets(q) for q in open_questions]
    if suggested_skills:
        state["suggested_skills"] = list(dict.fromkeys([*state.get("suggested_skills", []), *suggested_skills]))
    if touched_files:
        state["touched_files"] = list(dict.fromkeys([*state.get("touched_files", []), *touched_files]))[-15:]
    state["updated_at"] = now

    state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    # Sync active_projects index if present
    index_file = workspace / ".btb" / "ACTIVE_PROJECTS.json"
    if index_file.is_file():
        try:
            idx = json.loads(index_file.read_text(encoding="utf-8"))
            if isinstance(idx, dict) and slug in idx.get("projects", {}):
                idx["active_project"] = slug
                idx["projects"][slug]["current_phase"] = state["current_phase"]
                idx["projects"][slug]["status"] = state["status"]
                idx["projects"][slug]["active_brains"] = state["active_brains"]
                idx["projects"][slug]["updated_at"] = now
                idx["updated_at"] = now
                index_file.write_text(json.dumps(idx, indent=2) + "\n", encoding="utf-8")
        except (OSError, ValueError):
            pass

    lines = [
        f"# Session Handoff — {state['project_name']} (`{slug}`)\n",
        f"- **Updated**: {now}",
        f"- **Phase / Status**: `Phase {state['current_phase']}` ({state['status']})",
        f"- **Archetype**: `{state['archetype']}`",
        f"- **Active Brains**: {', '.join(state['active_brains']) if state['active_brains'] else 'none'}",
        "- **Verify First**: Check `git status`, active branch, and `CONSTRAINTS.json` before acting.",
    ]
    if state.get("last_summary"):
        lines.append(f"- **Recent Progress**: {state['last_summary']}")
    if state.get("locked_decisions"):
        lines.append("\n## Locked Decisions")
        lines.extend(f"- {item}" for item in state["locked_decisions"][-6:])
    if state.get("touched_files"):
        lines.append("\n## Key Files & Artifacts")
        lines.extend(f"- `{p}`" for p in state["touched_files"][-8:])
    if state.get("open_questions"):
        lines.append("\n## Open Questions")
        lines.extend(f"- {q}" for q in state["open_questions"])
    if state.get("suggested_skills"):
        lines.append("\n## Suggested Skills to Load")
        lines.extend(f"- `{s}`" for s in state["suggested_skills"])
    lines.append(f"\n## Exact Next Action\n{state.get('next_action') or 'Continue current phase per CONTEXT.md.'}\n")

    handoff_text = "\n".join(lines)
    if len(handoff_text.encode("utf-8")) > 2048:
        handoff_text = handoff_text[:1950].rstrip() + "\n\n*(Truncated to 2KB budget; see STATE.json)*\n"

    handoff_file = project_root / "HANDOFF.md"
    handoff_file.write_text(handoff_text, encoding="utf-8")
    return {
        "project_slug": slug,
        "project_root": str(project_root),
        "state_file": str(state_file),
        "handoff_file": str(handoff_file),
        "bytes": len(handoff_text.encode("utf-8")),
    }


def log_lesson(
    workspace: Path,
    fact_key: str,
    summary: str,
    scope: str = "project",
    status: str = "verified",
    source: str = "[OBS]",
) -> dict[str, Any]:
    """Append an observed operational lesson or contradiction to .btb/LESSONS.jsonl."""
    btb_dir = workspace / ".btb"
    btb_dir.mkdir(parents=True, exist_ok=True)
    lessons_file = btb_dir / "LESSONS.jsonl"
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "fact_key": fact_key.strip(),
        "summary": redact_secrets(summary.strip()),
        "scope": scope,
        "status": status,
        "source": source,
    }
    with lessons_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


def fold_lessons(workspace: Path, min_confirmations: int = 2) -> dict[str, Any]:
    """Promote repeatedly verified lessons into .btb/FACTS.json and prune contradicted ones."""
    btb_dir = workspace / ".btb"
    lessons_file = btb_dir / "LESSONS.jsonl"
    facts_file = btb_dir / "FACTS.json"

    aggregated: dict[str, dict[str, Any]] = {}
    if lessons_file.is_file():
        for raw_line in lessons_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except ValueError:
                continue
            key = str(item.get("fact_key", "")).strip()
            if not key:
                continue
            status = str(item.get("status", "verified")).strip().lower()
            rec = aggregated.setdefault(
                key,
                {
                    "fact_key": key,
                    "summary": "",
                    "scope": item.get("scope", "project"),
                    "confirmations": 0,
                    "contradicted": False,
                    "last_seen": item.get("timestamp", ""),
                },
            )
            if status == "contradicted":
                rec["contradicted"] = True
            elif status == "verified":
                rec["confirmations"] += 1
                rec["summary"] = item.get("summary", rec["summary"])
                rec["scope"] = item.get("scope", rec["scope"])
                rec["last_seen"] = item.get("timestamp", rec["last_seen"])

    promoted = [
        {
            "fact_key": rec["fact_key"],
            "summary": rec["summary"],
            "scope": rec["scope"],
            "confirmations": rec["confirmations"],
            "last_seen": rec["last_seen"],
        }
        for rec in aggregated.values()
        if not rec["contradicted"] and rec["confirmations"] >= max(1, min_confirmations)
    ]
    promoted.sort(key=lambda r: (-r["confirmations"], r["fact_key"]))

    facts_file.parent.mkdir(parents=True, exist_ok=True)
    facts_file.write_text(
        json.dumps(
            {
                "schema_version": "5.0",
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "min_confirmations": min_confirmations,
                "facts": promoted,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return {
        "total_keys_seen": len(aggregated),
        "promoted_count": len(promoted),
        "contradicted_pruned": sum(1 for r in aggregated.values() if r["contradicted"]),
        "facts_file": str(facts_file),
    }


def read_resume_status(workspace: Path, project_slug: str = "") -> dict[str, Any]:
    """Return compact resume state for active projects and confirmed facts."""
    btb_dir = workspace / ".btb"
    project_root, slug = resolve_project_root(workspace, project_slug)
    state_file = project_root / "STATE.json"
    handoff_file = project_root / "HANDOFF.md"
    facts_file = btb_dir / "FACTS.json"
    index_file = btb_dir / "ACTIVE_PROJECTS.json"

    return {
        "active_project": slug,
        "projects_index": json.loads(index_file.read_text(encoding="utf-8")) if index_file.is_file() else {},
        "state": json.loads(state_file.read_text(encoding="utf-8")) if state_file.is_file() else {},
        "handoff_preview": handoff_file.read_text(encoding="utf-8") if handoff_file.is_file() else "",
        "confirmed_facts": json.loads(facts_file.read_text(encoding="utf-8")).get("facts", []) if facts_file.is_file() else [],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage BTB session handoffs and verified lessons.")
    parser.add_argument("--workspace", default=".", help="Workspace root.")
    parser.add_argument("--project", default="", help="Project slug (defaults to active project).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    cp = sub.add_parser("checkpoint", help="Update STATE.json and write compact HANDOFF.md.")
    cp.add_argument("--phase", type=int, default=None)
    cp.add_argument("--status", default="")
    cp.add_argument("--summary", default="")
    cp.add_argument("--next-action", default="")
    cp.add_argument("--decision", action="append", default=[])
    cp.add_argument("--question", action="append", default=None)
    cp.add_argument("--skill", action="append", default=[])
    cp.add_argument("--file", action="append", default=[])

    ll = sub.add_parser("log-lesson", help="Append verified lesson or contradiction to LESSONS.jsonl.")
    ll.add_argument("--key", required=True)
    ll.add_argument("--summary", required=True)
    ll.add_argument("--scope", default="project")
    ll.add_argument("--status", choices=["verified", "contradicted"], default="verified")
    ll.add_argument("--source", default="[OBS]")

    fl = sub.add_parser("fold", help="Fold LESSONS.jsonl into confirmed FACTS.json.")
    fl.add_argument("--min-confirmations", type=int, default=2)

    sub.add_parser("status", help="Show active project handoff and confirmed facts.")

    args = parser.parse_args()
    ws = Path(args.workspace).resolve()

    if args.cmd == "checkpoint":
        res = checkpoint_handoff(
            ws,
            project_slug=args.project,
            phase=args.phase,
            status=args.status,
            summary=args.summary,
            next_action=args.next_action,
            decisions=args.decision,
            open_questions=args.question,
            suggested_skills=args.skill,
            touched_files=args.file,
        )
    elif args.cmd == "log-lesson":
        res = log_lesson(ws, args.key, args.summary, scope=args.scope, status=args.status, source=args.source)
    elif args.cmd == "fold":
        res = fold_lessons(ws, min_confirmations=args.min_confirmations)
    else:
        res = read_resume_status(ws, project_slug=args.project)

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
