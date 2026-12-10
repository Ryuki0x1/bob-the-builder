#!/usr/bin/env python3
"""Auto-create or clean up context-scoped BTB specialist subagent definitions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import btb_handoff  # noqa: E402

ROLE_CATALOG: dict[int, tuple[str, str, str, str]] = {
    2: (
        "btb-researcher",
        "Deep market, competitor, 1-2 star review, Skill/MCP radar, and live free-tier researcher.",
        "02_research",
        "Read CONSTRAINTS.json and 02_research/CONTEXT.md. Run Skill/MCP radar, gather primary-source facts, community reviews, and verified free-tier limits into 02_research/EVIDENCE.md.",
    ),
    4: (
        "btb-critic",
        "Cold blueprint critic verifying requirements, constraints, brain alignment, and evidence before coding.",
        "04_contract_critic",
        "Read CONSTRAINTS.json and 04_contract_critic/TRACEABILITY.md. Reject ambiguity, [UNVERIFIED] claims, or constraint violations before Phase 5.",
    ),
    5: (
        "btb-architect",
        "Systems architect for module layout, config boundaries, ADRs, time-boxed spikes, and primary-source upskilling.",
        "05_architecture",
        "Read CONSTRAINTS.json and 05_architecture/CONTEXT.md. Design modular employee-customizable architecture, log ADRs in DECISIONS.md, and distill unfamiliar SDK docs into SKILL_NOTES.md.",
    ),
    6: (
        "btb-builder",
        "Core software & automation engineer implementing modular code, workflows, and unit tests against locked specs.",
        "06_engineering",
        "Read CONSTRAINTS.json, BRAIN.md (if forged), and 05_architecture/ARCHITECTURE.md. Implement clean modular slices with tests and linters until green.",
    ),
    7: (
        "btb-qa",
        "Independent QA verifier running per-aspect tests and UI layout/box placement audits.",
        "07_qa",
        "Read CONSTRAINTS.json, 04_contract_critic/TRACEABILITY.md, and references/qa-verification.md. Run aspect-by-aspect QA tests cold after final edits and record [OBS] proofs.",
    ),
    8: (
        "btb-security",
        "Security engineer configuring Infisical/secrets, webhook HMAC/replay/idempotency, OWASP checks, and btb_audit.py.",
        "08_security",
        "Read CONSTRAINTS.json and 08_security/CONTEXT.md. Enforce zero hardcoded secrets, Infisical/platform secret wiring, webhook HMAC/idempotency, auth/input checks, and btb_audit.py pass.",
    ),
    9: (
        "btb-designer",
        "Design director building DESIGN.md, impeccable + taste-skill craft floor, non-slop UI registries, and visual checks.",
        "09_design",
        "Read CONSTRAINTS.json and 09_design/CONTEXT.md. Establish DESIGN.md, apply impeccable & taste-skill craft floor, and pass two-pass layout/box placement QA.",
    ),
    10: (
        "btb-demo",
        "Demo producer capturing real UI screenshots and scripted walkthrough demos.",
        "10_demo",
        "Read CONSTRAINTS.json and 10_demo/CONTEXT.md. Capture real screenshots or render product walkthroughs matching demo.format.",
    ),
    11: (
        "btb-publisher",
        "Release manager creating Employee Handoff Pack (docs/), README, SVG banners, sanitization, and GitHub publish.",
        "11_release",
        "Read CONSTRAINTS.json and 11_release/CONTEXT.md. Generate docs/ARCHITECTURE.md, CONFIGURATION.md, RUNBOOK.md, SECURITY.md, banners/Mermaid/README, run btb_audit.py --pre-publish --check-evidence, and follow publish_mode.",
    ),
}


def load_active_phases(workspace: Path, explicit_phases: str, project: str = "") -> list[int]:
    if explicit_phases.strip():
        return sorted({int(p.strip()) for p in explicit_phases.split(",") if p.strip()})
    project_root, _ = btb_handoff.resolve_project_root(workspace, project)
    constraints_file = project_root / "CONSTRAINTS.json"
    if not constraints_file.is_file():
        constraints_file = workspace / ".btb" / "CONSTRAINTS.json"
    if constraints_file.is_file():
        try:
            data = json.loads(constraints_file.read_text(encoding="utf-8"))
            phases = data.get("execution_plan", {}).get("active_phases")
            if isinstance(phases, list):
                return sorted({int(p) for p in phases})
        except (OSError, ValueError, TypeError):
            pass
    return sorted(ROLE_CATALOG.keys())


def render_markdown_agent(name: str, desc: str, body: str, claude_style: bool = False) -> str:
    lines = ["---", f"name: {name}", f"description: {desc}"]
    if claude_style:
        lines.append("maxTurns: 25")
    lines.extend(["---", "", body, ""])
    return "\n".join(lines)


def render_codex_toml(name: str, desc: str, body: str) -> str:
    safe_desc = desc.replace('"', '\\"')
    safe_body = body.replace('"""', '\\"\\"\\"')
    return (
        f'name = "{name}"\n'
        f'description = "{safe_desc}"\n'
        f'developer_instructions = """\n{safe_body}\n"""\n'
    )


def scaffold_agents(workspace: Path, harness: str, phases: list[int], project: str = "") -> list[str]:
    targets = ["antigravity", "codex", "claude"] if harness == "all" else [harness]
    written: list[str] = []
    project_root, slug = btb_handoff.resolve_project_root(workspace, project)
    rel_btb = project_root.relative_to(workspace).as_posix() if project_root.is_dir() else ".btb"

    for phase in phases:
        if phase not in ROLE_CATALOG:
            continue
        name, desc, stage, prompt = ROLE_CATALOG[phase]
        body = (
            f"You are `{name}` working on project `{slug}` (`{rel_btb}/{stage}/`).\n\n"
            f"{prompt}\n\n"
            "Rules:\n"
            f"- Enforce `{rel_btb}/CONSTRAINTS.json` (and `{rel_btb}/BRAIN.md` if present) strictly.\n"
            "- Tag verified tool/file outputs `[OBS]` and external URLs `[SRC:<url>]`; never fabricate unverified facts.\n"
        )

        if "antigravity" in targets:
            out = workspace / ".agents" / "agents" / f"{name}.md"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render_markdown_agent(name, desc, body, claude_style=False), encoding="utf-8")
            written.append(str(out.relative_to(workspace).as_posix()))

        if "claude" in targets:
            out = workspace / ".claude" / "agents" / f"{name}.md"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render_markdown_agent(name, desc, body, claude_style=True), encoding="utf-8")
            written.append(str(out.relative_to(workspace).as_posix()))

        if "codex" in targets:
            out = workspace / ".codex" / "agents" / f"{name}.toml"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render_codex_toml(name, desc, body), encoding="utf-8")
            written.append(str(out.relative_to(workspace).as_posix()))

    return written


def cleanup_btb_agents(workspace: Path) -> list[str]:
    removed: list[str] = []
    for rel_dir in (".agents/agents", ".claude/agents", ".codex/agents"):
        d = workspace / rel_dir
        if not d.is_dir():
            continue
        for f in d.glob("btb-*"):
            if f.is_file():
                f.unlink()
                removed.append(f.relative_to(workspace).as_posix())
    return removed


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-scaffold or clean BTB specialist subagent files.")
    parser.add_argument("--workspace", default=".", help="Workspace root.")
    parser.add_argument("--project", default="", help="Optional project slug for multi-project .btb/.")
    parser.add_argument(
        "--harness",
        choices=["antigravity", "codex", "claude", "all"],
        default="antigravity",
        help="Target harness agent config format.",
    )
    parser.add_argument("--phases", default="", help="Comma-separated active phase numbers (defaults to CONSTRAINTS.json).")
    parser.add_argument("--cleanup", action="store_true", help="Remove generated btb-* agent files.")
    parser.add_argument("--json", action="store_true", help="Output JSON summary.")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    if args.cleanup:
        removed = cleanup_btb_agents(workspace)
        payload: dict[str, Any] = {"mode": "cleanup", "removed": removed}
    else:
        phases = load_active_phases(workspace, args.phases, project=args.project)
        created = scaffold_agents(workspace, args.harness, phases, project=args.project)
        payload = {"mode": "scaffold", "harness": args.harness, "phases": phases, "created": created}

    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
