#!/usr/bin/env python3
"""Auto-create or clean up context-scoped BTB specialist subagent definitions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROLE_CATALOG: dict[int, tuple[str, str, str, str]] = {
    2: (
        "btb-researcher",
        "Deep market, competitor, 1-2 star review, and live free-tier researcher.",
        "02_research",
        "Read .btb/CONSTRAINTS.json and .btb/02_research/CONTEXT.md. Gather primary-source facts, community reviews, and verified free-tier limits into .btb/02_research/EVIDENCE.md.",
    ),
    4: (
        "btb-critic",
        "Cold blueprint critic verifying requirements, constraints, and evidence before coding.",
        "04_contract_critic",
        "Read .btb/CONSTRAINTS.json and .btb/04_contract_critic/TRACEABILITY.md. Reject ambiguity, [UNVERIFIED] claims, or constraint violations before Phase 5.",
    ),
    5: (
        "btb-architect",
        "Systems architect for module layout, ADRs, time-boxed spikes, and primary-source upskilling.",
        "05_architecture",
        "Read .btb/CONSTRAINTS.json and .btb/05_architecture/CONTEXT.md. Design modular architecture, log ADRs in DECISIONS.md, and distill unfamiliar SDK docs into SKILL_NOTES.md.",
    ),
    6: (
        "btb-builder",
        "Core software engineer implementing modular code and unit tests against locked specs.",
        "06_engineering",
        "Read .btb/CONSTRAINTS.json and .btb/05_architecture/ARCHITECTURE.md. Implement clean modular slices with tests and linters until green.",
    ),
    7: (
        "btb-qa",
        "Independent QA verifier running per-aspect tests and UI layout/box placement audits.",
        "07_qa",
        "Read .btb/CONSTRAINTS.json, .btb/04_contract_critic/TRACEABILITY.md, and references/qa-verification.md. Run aspect-by-aspect QA tests cold after final edits (functional, data, API, security, UI box/layout placement, build) and record [OBS] proofs.",
    ),
    8: (
        "btb-security",
        "Security engineer configuring Infisical/secrets hygiene, OWASP checks, and btb_audit.py.",
        "08_security",
        "Read .btb/CONSTRAINTS.json and .btb/08_security/CONTEXT.md. Enforce zero hardcoded secrets, Infisical/platform secret wiring, auth/input validation, and btb_audit.py pass.",
    ),
    9: (
        "btb-designer",
        "Design director building DESIGN.md, impeccable craft floor, non-slop UI registries, and visual checks.",
        "09_design",
        "Read .btb/CONSTRAINTS.json and .btb/09_design/CONTEXT.md. Establish DESIGN.md, apply impeccable craft floor & non-slop registries, and pass two-pass layout/box placement QA.",
    ),
    10: (
        "btb-demo",
        "Demo producer capturing real UI screenshots and scripted walkthrough demos.",
        "10_demo",
        "Read .btb/CONSTRAINTS.json and .btb/10_demo/CONTEXT.md. Capture real screenshots or render product walkthroughs matching demo.format.",
    ),
    11: (
        "btb-publisher",
        "Release manager creating repo-aware README, SVG banners, sanitization, and GitHub publish.",
        "11_release",
        "Read .btb/CONSTRAINTS.json and .btb/11_release/CONTEXT.md. Scan repo personality, generate banners/Mermaid/README, run btb_audit.py --pre-publish --check-evidence, and follow publish_mode.",
    ),
}


def load_active_phases(workspace: Path, explicit_phases: str) -> list[int]:
    if explicit_phases.strip():
        return sorted({int(p.strip()) for p in explicit_phases.split(",") if p.strip()})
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


def scaffold_agents(workspace: Path, harness: str, phases: list[int]) -> list[str]:
    targets = ["antigravity", "codex", "claude"] if harness == "all" else [harness]
    written: list[str] = []

    for phase in phases:
        if phase not in ROLE_CATALOG:
            continue
        name, desc, stage, prompt = ROLE_CATALOG[phase]
        body = (
            f"You are `{name}` working exclusively on stage `.btb/{stage}/`.\n\n"
            f"{prompt}\n\n"
            "Rules:\n"
            "- Enforce `.btb/CONSTRAINTS.json` strictly.\n"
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
        phases = load_active_phases(workspace, args.phases)
        created = scaffold_agents(workspace, args.harness, phases)
        payload = {"mode": "scaffold", "harness": args.harness, "phases": phases, "created": created}

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
