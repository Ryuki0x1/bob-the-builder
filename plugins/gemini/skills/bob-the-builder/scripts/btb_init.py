#!/usr/bin/env python3
"""Initialize .btb/ workspace state and discover installed local skills across harnesses."""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import date
from pathlib import Path
from typing import Any

POD_KEYWORDS: dict[str, tuple[str, ...]] = {
    "pod_1_discovery_arch": (
        "grill",
        "research",
        "agent-reach",
        "icm-architect",
        "mcpfs",
        "domain-modeling",
        "wayfinder",
        "to-spec",
        "to-tickets",
        "to-questionnaire",
        "loop-me",
        "codebase-design",
        "software-factory",
        "archify",
        "prototype",
        "cloudflare",
        "plan",
        "architect",
    ),
    "pod_2_engineering_hardening": (
        "implement",
        "tdd",
        "diagnos",
        "code-review",
        "security",
        "infisical",
        "git-guardrails",
        "pre-commit",
        "deep-modules",
        "workers-",
        "frameworks-on-cloudflare",
        "nextjs-on-cloudflare",
        "durable-objects",
        "react-best-practices",
        "test",
        "lint",
    ),
    "pod_3_ui_ux": (
        "impeccable",
        "ui-ux",
        "unslop",
        "awesome-design-md",
        "frontend-design",
        "web-design",
        "web-perf",
        "seo",
        "design",
        "accessibility",
    ),
    "pod_4_branding_publish": (
        "logo-design",
        "canvas-design",
        "brand",
        "product-demo",
        "readme-skill",
        "readme-screenshots",
        "remotion",
        "playwright",
        "archify",
        "pr",
        "github",
        "publish",
        "banner",
    ),
}


def parse_frontmatter(skill_md: Path) -> dict[str, str]:
    """Parse name and description from SKILL.md YAML frontmatter using stdlib only."""
    try:
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {}

    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    if not match:
        return {}

    fm_lines = match.group(1).splitlines()
    data: dict[str, str] = {}
    current_key: str | None = None
    buffer: list[str] = []

    for line in fm_lines:
        key_match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if key_match and not line.startswith((" ", "\t")):
            if current_key is not None:
                data[current_key] = " ".join(buffer).strip().strip("\"'")
            current_key = key_match.group(1)
            val = key_match.group(2).strip()
            buffer = [] if val in (">", ">-", "|", "|-", "") else [val]
        elif current_key is not None and (line.startswith((" ", "\t")) or not line.strip()):
            if line.strip():
                buffer.append(line.strip())

    if current_key is not None:
        data[current_key] = " ".join(buffer).strip().strip("\"'")

    return data


def classify_pods(name: str, description: str) -> list[str]:
    """Classify a skill into one or more BTB domain pods."""
    haystack = f"{name} {description}".lower()
    pods = [
        pod
        for pod, keywords in POD_KEYWORDS.items()
        if any(kw in haystack for kw in keywords)
    ]
    return pods or ["other"]


def default_skill_roots(workspace: Path) -> list[Path]:
    """Return standard cross-harness skill discovery directories."""
    home = Path.home()
    roots = [
        workspace / ".agents" / "skills",
        workspace / ".claude" / "skills",
        workspace / ".cursor" / "skills",
        home / ".codex" / "skills",
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".gemini" / "skills",
        home / ".gemini" / "config" / "skills",
    ]
    plugins_dir = home / ".gemini" / "config" / "plugins"
    if plugins_dir.is_dir():
        for plugin in plugins_dir.iterdir():
            if plugin.is_dir() and (plugin / "skills").is_dir():
                roots.append(plugin / "skills")
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        roots.append(Path(codex_home) / "skills")
    return roots


def discover_skills(workspace: Path, extra_dirs: list[Path]) -> list[dict[str, Any]]:
    """Discover installed skills without duplicating by resolved path or name."""
    seen_paths: set[Path] = set()
    discovered: list[dict[str, Any]] = []

    for root in [*default_skill_roots(workspace), *extra_dirs]:
        if not root.is_dir():
            continue
        for entry in sorted(root.iterdir(), key=lambda p: p.name.lower()):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            skill_md = entry / "SKILL.md"
            if not skill_md.is_file():
                continue
            resolved = skill_md.resolve()
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
            meta = parse_frontmatter(skill_md)
            name = meta.get("name") or entry.name
            desc = meta.get("description", "")
            discovered.append(
                {
                    "name": name,
                    "description": desc[:240],
                    "path": str(skill_md),
                    "source_root": str(root),
                    "pods": classify_pods(name, desc),
                }
            )
    return discovered


def scaffold_btb_dir(workspace: Path, project_name: str, registry: list[dict[str, Any]]) -> Path:
    """Create .btb/ state files if they do not already exist."""
    btb_dir = workspace / ".btb"
    btb_dir.mkdir(parents=True, exist_ok=True)

    constraints_path = btb_dir / "CONSTRAINTS.json"
    if not constraints_path.exists():
        starter = {
            "schema_version": "4.0",
            "project_name": project_name,
            "goal": "TBD - populate after Phase 1/3 user Q&A",
            "user_experience_level": "beginner",
            "orchestration": {
                "mode": "in_chat_subagents",
                "cli_provider": "auto",
                "auto_scaffold_agents": True,
                "decision_owner": "btb_auto_with_confirm",
            },
            "execution_plan": {
                "project_archetype": "web_app_or_saas",
                "active_phases": [0, 1, 2, 3, 4, 5, 6, 7, 11],
                "selected_skills": [],
                "skipped": [],
            },
            "budget": {
                "mode": "free_tier_only",
                "max_monthly_usd": 0,
                "approved_free_tier_services": [],
                "verified_at": date.today().isoformat(),
            },
            "references": [],
            "constraints": {
                "required_stack": [],
                "banned_tools": [],
                "hosting_target": "TBD",
                "ui_registry_preference": [],
                "compliance_or_privacy": [],
                "non_negotiables": [],
                "license": "MIT",
            },
            "security": {
                "secrets_manager": "infisical",
                "auth_strategy": "TBD",
            },
            "demo": {
                "requested": False,
                "format": "none",
                "toolkit": "",
            },
            "publish": {
                "publish_mode": "confirm",
                "repo_visibility": "public",
                "semantic_version": "v0.1.0",
                "topics": [],
            },
        }
        constraints_path.write_text(json.dumps(starter, indent=2) + "\n", encoding="utf-8")

    icm_stages: list[tuple[str, str, str, str]] = [
        ("01_intake_qna", "../CONSTRAINTS.json, initial prompt", "Pre-research Q&A (goal, refs, budget, control, orchestration mode)", "INTAKE.md"),
        ("02_research", "../CONSTRAINTS.json, ../01_intake_qna/INTAKE.md", "Competitors, 1-2 star reviews, toolfolio.com, live free-tier limits", "EVIDENCE.md"),
        ("03_blueprint_qna", "../CONSTRAINTS.json, ../02_research/EVIDENCE.md", "Post-research full Q&A (scope, stack, hosting, structure, UI, demo, publish)", "BLUEPRINT_QNA.md"),
        ("04_contract_critic", "../CONSTRAINTS.json, ../03_blueprint_qna/BLUEPRINT_QNA.md", "Context execution_plan, SPEC & TRACEABILITY lock, auto-subagents, Critic Gate", "SPEC.md, TRACEABILITY.md"),
        ("05_architecture", "../CONSTRAINTS.json, ../04_contract_critic/SPEC.md", "Modules, ICM layout, ADRs, time-boxed spikes, primary-source upskilling", "ARCHITECTURE.md, DECISIONS.md, SKILL_NOTES.md"),
        ("06_engineering", "../CONSTRAINTS.json, ../05_architecture/ARCHITECTURE.md", "Scaffold, TDD/modular code, lint/typecheck", "STATUS.md"),
        ("07_qa", "../CONSTRAINTS.json, ../04_contract_critic/TRACEABILITY.md", "Aspect-by-aspect cold QA + UI box/layout placement audit, fill [OBS] proofs", "QA_REPORT.md"),
        ("08_security", "../CONSTRAINTS.json, repo manifests & source", "Conditional: Infisical/secrets, OWASP hardening, btb_audit.py", "AUDIT_LOG.md"),
        ("09_design", "../CONSTRAINTS.json, ../04_contract_critic/SPEC.md", "Conditional: DESIGN.md tokens, non-slop UI registries, logo/visual checks", "DESIGN_BRIEF.md"),
        ("10_demo", "../CONSTRAINTS.json, running app/build", "Conditional: readme-screenshots & product-demo-agent-toolkit/Remotion", "STORYBOARD.md"),
        ("11_release", "../CONSTRAINTS.json, full verified repo", "Repo scan README, SVG banners, btb_audit.py, btb_sanitize.py, publish", "RELEASE_MANIFEST.md"),
    ]

    index_path = btb_dir / "CONTEXT.md"
    if not index_path.exists():
        lines = [
            "# BTB ICM Workspace Index\n",
            "Read `CONSTRAINTS.json` (`orchestration` & `execution_plan`) and only the active numbered stage folder.\n",
            "| Stage Folder | Reads | Writes |\n|---|---|---|\n",
        ]
        for folder, reads, _, writes in icm_stages:
            lines.append(f"| `{folder}/` | {reads} | `{writes}` |\n")
        index_path.write_text("".join(lines), encoding="utf-8")

    for folder, reads, process, writes in icm_stages:
        stage_dir = btb_dir / folder
        stage_dir.mkdir(parents=True, exist_ok=True)
        ctx_file = stage_dir / "CONTEXT.md"
        if not ctx_file.exists():
            ctx_file.write_text(
                f"# Stage {folder}\n\n"
                f"- **Inputs**: {reads}\n"
                f"- **Process**: {process}\n"
                f"- **Outputs**: {writes}\n"
                f"- **Check**: Must comply with `../CONSTRAINTS.json`.\n",
                encoding="utf-8",
            )

    evidence_path = btb_dir / "02_research" / "EVIDENCE.md"
    if not evidence_path.exists():
        evidence_path.write_text(
            "# BTB Primary-Source Evidence Ledger\n\n"
            "Record every verified external source (official docs, free-tier limits, library versions) below.\n\n"
            "| Date | Topic / Claim | Source URL | Verified Summary |\n"
            "|---|---|---|---|\n",
            encoding="utf-8",
        )

    trace_path = btb_dir / "04_contract_critic" / "TRACEABILITY.md"
    if not trace_path.exists():
        trace_path.write_text(
            "# Requirement & Constraint Traceability Matrix\n\n"
            "Every requirement/constraint starts PENDING and requires an `[OBS]` or `[SRC:<url>]` proof in Phase 7/11.\n\n"
            "| ID | Requirement / Constraint | Verification Method | Status | Observed Proof |\n"
            "|---|---|---|---|---|\n",
            encoding="utf-8",
        )

    decisions_path = btb_dir / "05_architecture" / "DECISIONS.md"
    if not decisions_path.exists():
        decisions_path.write_text(
            "# Architecture & Scope Decisions (ADRs)\n\n"
            "Log locked user answers, reference fidelity choices, and technical trade-offs.\n",
            encoding="utf-8",
        )

    notes_path = btb_dir / "05_architecture" / "SKILL_NOTES.md"
    if not notes_path.exists():
        notes_path.write_text(
            "# Dynamic Upskill Notes\n\n"
            "Distilled primary-source API patterns and anti-patterns gathered during Phase 5+.\n",
            encoding="utf-8",
        )

    registry_payload = {
        "generated_on": date.today().isoformat(),
        "total_skills": len(registry),
        "skills": registry,
    }
    (btb_dir / "SKILL_REGISTRY.json").write_text(
        json.dumps(registry_payload, indent=2) + "\n", encoding="utf-8"
    )
    return btb_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize .btb/ state and discover local skills.")
    parser.add_argument("--workspace", default=".", help="Target project workspace directory.")
    parser.add_argument("--project-name", default="", help="Optional project name override.")
    parser.add_argument(
        "--extra-skill-dir",
        action="append",
        default=[],
        help="Additional skill directory to scan (repeatable).",
    )
    parser.add_argument("--json", action="store_true", help="Print compact JSON summary.")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    project_name = args.project_name.strip() or workspace.name
    extra_dirs = [Path(p).expanduser().resolve() for p in args.extra_skill_dir]

    skills = discover_skills(workspace, extra_dirs)
    btb_dir = scaffold_btb_dir(workspace, project_name, skills)

    pod_counts: dict[str, int] = {}
    for item in skills:
        for pod in item["pods"]:
            pod_counts[pod] = pod_counts.get(pod, 0) + 1

    summary = {
        "workspace": str(workspace),
        "btb_dir": str(btb_dir),
        "discovered_skills": len(skills),
        "pod_counts": pod_counts,
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Initialized BTB state in: {btb_dir}")
        print(f"Discovered {len(skills)} local skills -> {btb_dir / 'SKILL_REGISTRY.json'}")
        for pod, count in sorted(pod_counts.items()):
            print(f"  - {pod}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
