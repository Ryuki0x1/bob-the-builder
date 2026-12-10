#!/usr/bin/env python3
"""Antigravity lifecycle hook handler for BTB session continuity and deterministic loop guarding."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any


def _find_btb_workspace(payload: dict[str, Any]) -> Path | None:
    """Locate the active .btb/ workspace from hook payload without touching unrelated repos."""
    candidates: list[Path] = []
    cwd = str(payload.get("cwd", "")).strip()
    if cwd:
        candidates.append(Path(cwd))
    for ws in payload.get("workspacePaths") or []:
        if ws:
            candidates.append(Path(str(ws)))

    for base in candidates:
        if (base / ".btb").is_dir():
            return base
    return None


def _normalize_error_signature(tool_name: str, error_text: str, args: Any) -> str:
    """Create a stable short hash for repeated identical failures."""
    cmd_hint = ""
    if isinstance(args, dict):
        cmd_hint = str(args.get("CommandLine") or args.get("Path") or "")[:120]
    raw = f"{tool_name}|{cmd_hint}|{error_text.strip()[:240]}"
    return hashlib.sha256(raw.encode("utf-8", errors="ignore")).hexdigest()[:16]


def _load_hook_state(btb_dir: Path) -> dict[str, Any]:
    state_file = btb_dir / ".hook_state.json"
    if state_file.is_file():
        try:
            data = json.loads(state_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, ValueError):
            pass
    return {"sessions": {}}


def _save_hook_state(btb_dir: Path, state: dict[str, Any]) -> None:
    state_file = btb_dir / ".hook_state.json"
    state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def _build_session_context(workspace: Path) -> str:
    """Build concise (<2KB) startup context from ACTIVE_PROJECTS.json, HANDOFF.md, and FACTS.json."""
    btb_dir = workspace / ".btb"
    parts: list[str] = ["[BTB Session Memory Active]"]

    active_slug = ""
    index_file = btb_dir / "ACTIVE_PROJECTS.json"
    if index_file.is_file():
        try:
            idx = json.loads(index_file.read_text(encoding="utf-8"))
            active_slug = str(idx.get("active_project", "")).strip()
            projects = idx.get("projects", {})
            if projects:
                summary = ", ".join(
                    f"{k}(phase {v.get('current_phase', 0)}, {v.get('archetype', '?')})"
                    for k, v in list(projects.items())[:5]
                )
                parts.append(f"Registered Projects: {summary}. Active: `{active_slug}`.")
        except (OSError, ValueError):
            pass

    handoff_path = btb_dir / "HANDOFF.md"
    if active_slug and (btb_dir / "projects" / active_slug / "HANDOFF.md").is_file():
        handoff_path = btb_dir / "projects" / active_slug / "HANDOFF.md"
    if handoff_path.is_file():
        snippet = handoff_path.read_text(encoding="utf-8", errors="ignore").strip()[:1100]
        parts.append(snippet)

    facts_file = btb_dir / "FACTS.json"
    if facts_file.is_file():
        try:
            facts = json.loads(facts_file.read_text(encoding="utf-8")).get("facts", [])
            if facts:
                fact_lines = [f"- {f.get('fact_key')}: {f.get('summary')}" for f in facts[:6]]
                parts.append("Confirmed Repo Facts:\n" + "\n".join(fact_lines))
        except (OSError, ValueError):
            pass

    text = "\n\n".join(parts)
    return text[:1900]


def handle_hook_event(payload: dict[str, Any]) -> dict[str, Any]:
    """Process one Antigravity lifecycle hook event deterministically."""
    workspace = _find_btb_workspace(payload)
    if workspace is None:
        return {}

    btb_dir = workspace / ".btb"
    event = str(payload.get("hookEventName", "")).strip()
    convo_id = str(payload.get("conversationId", "default")).strip() or "default"

    if event == "SessionStart":
        msg = _build_session_context(workspace)
        return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}

    if event == "PostToolUse":
        tool_call = payload.get("toolCall") or {}
        tool_name = str(tool_call.get("name", ""))
        error_text = str(payload.get("error", "") or "").strip()
        state = _load_hook_state(btb_dir)
        sess = state.setdefault("sessions", {}).setdefault(
            convo_id, {"last_sig": "", "streak": 0, "pending_alert": False}
        )
        if error_text:
            sig = _normalize_error_signature(tool_name, error_text, tool_call.get("args"))
            if sess.get("last_sig") == sig:
                sess["streak"] = int(sess.get("streak", 0)) + 1
            else:
                sess["last_sig"] = sig
                sess["streak"] = 1
            if sess["streak"] >= 3:
                sess["pending_alert"] = True
                sess["alert_tool"] = tool_name
                sess["alert_error"] = error_text[:180]
        else:
            sess["last_sig"] = ""
            sess["streak"] = 0
            sess["pending_alert"] = False
        _save_hook_state(btb_dir, state)
        return {}

    if event == "PreInvocation":
        state = _load_hook_state(btb_dir)
        sess = state.get("sessions", {}).get(convo_id)
        if isinstance(sess, dict) and sess.get("pending_alert"):
            tool_name = sess.get("alert_tool", "tool")
            err = sess.get("alert_error", "error")
            sess["pending_alert"] = False
            sess["streak"] = 0
            _save_hook_state(btb_dir, state)
            msg = (
                f"[BTB Loop Guard] `{tool_name}` failed identically 3+ times ({err}). "
                "Stop repeating the same command. Diagnose root cause, inspect config/docs/env, "
                "or spawn a fresh subagent / ask the user."
            )
            return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}
        return {}

    return {}


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        print("{}")
        return 0
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            print("{}")
            return 0
    except ValueError:
        print("{}")
        return 0

    result = handle_hook_event(payload)
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
