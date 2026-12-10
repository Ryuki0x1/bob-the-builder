#!/usr/bin/env python3
"""Initialize .btb/ single- or multi-project state and index installed skills across harnesses."""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

POD_KEYWORDS: dict[str, tuple[str, ...]] = {
    "pod_0_automation_devops": (
        "n8n",
        "make",
        "zapier",
        "webhook",
        "automation",
        "workflow",
        "devops",
        "cicd",
        "ci-cd",
        "docker",
        "kubernetes",
        "terraform",
        "ansible",
        "handoff",
        "mcp",
        "superpowers",
    ),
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
        "skill-creator",
        "find-skills",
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
        "insecure-defaults",
        "verification",
    ),
    "pod_3_ui_ux": (
        "impeccable",
        "taste",
        "design-taste",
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
        "webreel",
        "ui-demo",
    ),
}

ICM_STAGES: list[tuple[str, str, str, str]] = [
    ("01_intake_qna", "../CONSTRAINTS.json, initial prompt", "Pre-research Q&A (goal, refs, accounts, budget, control, orchestration mode)", "INTAKE.md"),
    ("02_research", "../CONSTRAINTS.json, ../01_intake_qna/INTAKE.md", "Competitors, 1-2 star reviews, Skill/MCP radar, deployment & live free-tier limits", "EVIDENCE.md"),
    ("03_blueprint_qna", "../CONSTRAINTS.json, ../02_research/EVIDENCE.md", "Post-research full Q&A (scope, workflow, accounts/MCPs, stack, hosting, structure, UI, demo, handoff, publish)", "BLUEPRINT_QNA.md"),
    ("04_contract_critic", "../CONSTRAINTS.json, ../03_blueprint_qna/BLUEPRINT_QNA.md", "Context execution_plan, Brain Forge, SPEC & TRACEABILITY lock, auto-subagents, Critic Gate", "SPEC.md, TRACEABILITY.md"),
    ("05_architecture", "../CONSTRAINTS.json, ../04_contract_critic/SPEC.md", "Modules, ICM/config boundaries, ADRs, time-boxed spikes, primary-source upskilling", "ARCHITECTURE.md, DECISIONS.md, SKILL_NOTES.md"),
    ("06_engineering", "../CONSTRAINTS.json, ../05_architecture/ARCHITECTURE.md", "Scaffold, TDD/modular code, workflow exports, lint/typecheck", "STATUS.md"),
    ("07_qa", "../CONSTRAINTS.json, ../04_contract_critic/TRACEABILITY.md", "Aspect-by-aspect cold QA + UI box/layout placement audit, fill [OBS] proofs", "QA_REPORT.md"),
    ("08_security", "../CONSTRAINTS.json, repo manifests & source", "Conditional: Infisical/secrets, webhook HMAC/replay/idempotency, OWASP hardening, btb_audit.py", "AUDIT_LOG.md"),
    ("09_design", "../CONSTRAINTS.json, ../04_contract_critic/SPEC.md", "Conditional: DESIGN.md tokens, impeccable + taste-skill craft floor, non-slop UI registries, visual checks", "DESIGN_BRIEF.md"),
    ("10_demo", "../CONSTRAINTS.json, running app/build", "Conditional: readme-screenshots & product-demo-agent-toolkit/Remotion/webreel", "STORYBOARD.md"),
    ("11_release", "../CONSTRAINTS.json, full verified repo", "Employee Handoff Pack (docs/), README, SVG banners, btb_audit.py, btb_sanitize.py, publish", "RELEASE_MANIFEST.md"),
]


def slugify(value: str) -> str:
    """Convert arbitrary project name into a clean lowercase kebab-case slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return cleaned or "default-project"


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
    for plugin_root in (home / ".gemini" / "config" / "plugins", home / ".gemini" / "antigravity" / "plugins"):
        if plugin_root.is_dir():
            for plugin in plugin_root.iterdir():
                if plugin.is_dir() and (plugin / "skills").is_dir():
                    roots.append(plugin / "skills")
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        roots.append(Path(codex_home) / "skills")
    return roots


def _iter_skill_files(root: Path) -> list[Path]:
    """Find SKILL.md at depth 1 (<root>/<skill>/SKILL.md) and depth 2 (<root>/<group>/<skill>/SKILL.md)."""
    results: list[Path] = []
    for entry in sorted(root.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        direct = entry / "SKILL.md"
        if direct.is_file():
            results.append(direct)
            continue
        for sub in sorted(entry.iterdir(), key=lambda p: p.name.lower()):
            if sub.is_dir() and not sub.name.startswith(".") and (sub / "SKILL.md").is_file():
                results.append(sub / "SKILL.md")
    return results


def discover_skills(workspace: Path, extra_dirs: list[Path]) -> list[dict[str, Any]]:
    """Discover installed skills without duplicating by resolved path."""
    seen_paths: set[Path] = set()
    discovered: list[dict[str, Any]] = []

    for root in [*default_skill_roots(workspace), *extra_dirs]:
        if not root.is_dir():
            continue
        for skill_md in _iter_skill_files(root):
            resolved = skill_md.resolve()
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
            meta = parse_frontmatter(skill_md)
            name = meta.get("name") or skill_md.parent.name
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


def build_starter_constraints(
    project_name: str,
    project_slug: str,
    archetype: str = "web_app_or_saas",
    active_brains: list[str] | None = None,
) -> dict[str, Any]:
    """Construct a schema-v5 starter CONSTRAINTS.json payload."""
    default_phases = [0, 1, 2, 3, 4, 5, 6, 7, 11]
    if archetype == "automation_and_integrations":
        default_phases = [0, 1, 2, 3, 4, 5, 6, 7, 8, 11]
    elif archetype in {"web_app_or_saas", "ai_agent_app"}:
        default_phases = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11]

    return {
        "schema_version": "5.0",
        "project_name": project_name,
        "project_slug": project_slug,
        "goal": "TBD - populate after Phase 1/3 user Q&A",
        "user_experience_level": "beginner",
        "orchestration": {
            "mode": "in_chat_subagents",
            "cli_provider": "auto",
            "auto_scaffold_agents": True,
            "decision_owner": "btb_auto_with_confirm",
        },
        "execution_plan": {
            "project_archetype": archetype,
            "active_phases": default_phases,
            "active_brains": active_brains or [],
            "selected_skills": [],
            "skipped": [],
        },
        "connectivity": {
            "platforms": [],
            "deployment_target": "TBD",
            "accounts": [],
            "mcp_servers": [],
            "webhook_security": {
                "hmac_verified": archetype == "automation_and_integrations",
                "timestamp_replay_window_sec": 300,
                "idempotency_store": "TBD",
                "dead_letter_strategy": "TBD",
            },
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
        "handoff": {
            "employee_handoff_pack": True,
            "docs_dir": "docs",
            "preserve_project_memory_on_sanitize": False,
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


def _scaffold_project_stage_tree(
    project_root: Path,
    project_name: str,
    project_slug: str,
    archetype: str,
    brains: list[str],
) -> None:
    """Create CONSTRAINTS.json, STATE.json, HANDOFF.md, and ICM stage folders under project_root."""
    project_root.mkdir(parents=True, exist_ok=True)
    constraints_path = project_root / "CONSTRAINTS.json"
    if not constraints_path.exists():
        starter = build_starter_constraints(project_name, project_slug, archetype, brains)
        constraints_path.write_text(json.dumps(starter, indent=2) + "\n", encoding="utf-8")

    index_path = project_root / "CONTEXT.md"
    if not index_path.exists():
        lines = [
            f"# BTB ICM Workspace Index ({project_name})\n",
            "Read `CONSTRAINTS.json` (`orchestration` & `execution_plan`) and only the active numbered stage folder.\n",
            "| Stage Folder | Reads | Writes |\n|---|---|---|\n",
        ]
        for folder, reads, _, writes in ICM_STAGES:
            lines.append(f"| `{folder}/` | {reads} | `{writes}` |\n")
        index_path.write_text("".join(lines), encoding="utf-8")

    for folder, reads, process, writes in ICM_STAGES:
        stage_dir = project_root / folder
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

    evidence_path = project_root / "02_research" / "EVIDENCE.md"
    if not evidence_path.exists():
        evidence_path.write_text(
            "# BTB Primary-Source Evidence Ledger\n\n"
            "Record every verified external source (official docs, free-tier limits, library versions, MCP servers) below.\n\n"
            "| Date | Topic / Claim | Source URL | Verified Summary |\n"
            "|---|---|---|---|\n",
            encoding="utf-8",
        )

    trace_path = project_root / "04_contract_critic" / "TRACEABILITY.md"
    if not trace_path.exists():
        trace_path.write_text(
            "# Requirement & Constraint Traceability Matrix\n\n"
            "Every requirement/constraint starts PENDING and requires an `[OBS]` or `[SRC:<url>]` proof in Phase 7/11.\n\n"
            "| ID | Requirement / Constraint | Verification Method | Status | Observed Proof |\n"
            "|---|---|---|---|---|\n",
            encoding="utf-8",
        )

    decisions_path = project_root / "05_architecture" / "DECISIONS.md"
    if not decisions_path.exists():
        decisions_path.write_text(
            "# Architecture & Scope Decisions (ADRs)\n\n"
            "Log locked user answers, reference fidelity choices, and technical trade-offs.\n",
            encoding="utf-8",
        )

    notes_path = project_root / "05_architecture" / "SKILL_NOTES.md"
    if not notes_path.exists():
        notes_path.write_text(
            "# Dynamic Upskill Notes\n\n"
            "Distilled primary-source API patterns and anti-patterns gathered during Phase 5+.\n",
            encoding="utf-8",
        )

    now = datetime.now(timezone.utc).isoformat()
    state_path = project_root / "STATE.json"
    if not state_path.exists():
        state_path.write_text(
            json.dumps(
                {
                    "project_slug": project_slug,
                    "project_name": project_name,
                    "archetype": archetype,
                    "current_phase": 0,
                    "status": "initialized",
                    "active_brains": brains,
                    "locked_decisions": [],
                    "open_questions": [],
                    "next_action": "Run Phase 1 Pre-Research Q&A and update 01_intake_qna/INTAKE.md",
                    "updated_at": now,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    handoff_path = project_root / "HANDOFF.md"
    if not handoff_path.exists():
        handoff_path.write_text(
            f"# Session Handoff — {project_name} (`{project_slug}`)\n\n"
            f"- **Updated**: {now}\n"
            "- **Current Phase**: `0` (Bootstrap)\n"
            f"- **Archetype**: `{archetype}`\n"
            f"- **Active Brains**: {', '.join(brains) if brains else 'TBD'}\n"
            "- **State Warning**: Verify live `git status`, active branch, and `CONSTRAINTS.json` before acting.\n"
            "- **Next Safe Action**: Complete Phase 1 Intake Q&A (`01_intake_qna/INTAKE.md`).\n",
            encoding="utf-8",
        )


def _update_active_projects_index(
    btb_dir: Path,
    project_name: str,
    project_slug: str,
    rel_path: str,
    archetype: str,
    brains: list[str],
    set_active: bool = True,
) -> Path:
    """Register or update a project entry in .btb/ACTIVE_PROJECTS.json."""
    index_file = btb_dir / "ACTIVE_PROJECTS.json"
    now = datetime.now(timezone.utc).isoformat()
    payload: dict[str, Any] = {
        "schema_version": "5.0",
        "active_project": project_slug,
        "projects": {},
        "shared_links": [],
        "updated_at": now,
    }
    if index_file.is_file():
        try:
            existing = json.loads(index_file.read_text(encoding="utf-8"))
            if isinstance(existing, dict):
                payload.update(existing)
        except (OSError, ValueError):
            pass

    projects = payload.setdefault("projects", {})
    projects[project_slug] = {
        "project_name": project_name,
        "path": rel_path,
        "archetype": archetype,
        "active_brains": brains,
        "status": projects.get(project_slug, {}).get("status", "initialized"),
        "current_phase": projects.get(project_slug, {}).get("current_phase", 0),
        "updated_at": now,
    }
    if set_active or not payload.get("active_project"):
        payload["active_project"] = project_slug
    payload["updated_at"] = now

    index_file.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return index_file


def scaffold_btb_dir(
    workspace: Path,
    project_name: str,
    registry: list[dict[str, Any]],
    project_slug: str = "",
    multi_project: bool = False,
    archetype: str = "web_app_or_saas",
    brains: list[str] | None = None,
) -> Path:
    """Create .btb/ workspace state (single-project root or isolated .btb/projects/<slug>/)."""
    btb_dir = workspace / ".btb"
    btb_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(project_slug or project_name)
    active_brains = list(brains or [])

    if multi_project:
        rel_path = f"projects/{slug}"
        target_root = btb_dir / "projects" / slug
    else:
        rel_path = "."
        target_root = btb_dir

    _scaffold_project_stage_tree(target_root, project_name, slug, archetype, active_brains)
    _update_active_projects_index(btb_dir, project_name, slug, rel_path, archetype, active_brains)

    facts_file = btb_dir / "FACTS.json"
    if not facts_file.exists():
        facts_file.write_text(
            json.dumps({"schema_version": "5.0", "facts": []}, indent=2) + "\n",
            encoding="utf-8",
        )

    lessons_file = btb_dir / "LESSONS.jsonl"
    if not lessons_file.exists():
        lessons_file.write_text("", encoding="utf-8")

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
    parser.add_argument("--project", default="", help="Project slug for multi-project mode (.btb/projects/<slug>/).")
    parser.add_argument("--multi", action="store_true", help="Store project state under .btb/projects/<slug>/ even if --project is omitted.")
    parser.add_argument(
        "--archetype",
        default="web_app_or_saas",
        choices=[
            "cli_or_library",
            "backend_api_or_pipeline",
            "web_app_or_saas",
            "ai_agent_app",
            "landing_or_static",
            "agent_workspace_or_icm",
            "mobile_or_desktop",
            "automation_and_integrations",
        ],
        help="Initial project archetype.",
    )
    parser.add_argument("--brain", action="append", default=[], help="Attach initial brain name (repeatable).")
    parser.add_argument(
        "--extra-skill-dir",
        action="append",
        default=[],
        help="Additional skill directory to scan (repeatable).",
    )
    parser.add_argument("--json", action="store_true", help="Print compact JSON summary.")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    project_name = args.project_name.strip() or (args.project.strip() or workspace.name)
    multi_project = bool(args.multi or args.project.strip())
    slug = slugify(args.project.strip() or project_name)
    extra_dirs = [Path(p).expanduser().resolve() for p in args.extra_skill_dir]

    skills = discover_skills(workspace, extra_dirs)
    btb_dir = scaffold_btb_dir(
        workspace,
        project_name,
        skills,
        project_slug=slug,
        multi_project=multi_project,
        archetype=args.archetype,
        brains=args.brain,
    )

    pod_counts: dict[str, int] = {}
    for item in skills:
        for pod in item["pods"]:
            pod_counts[pod] = pod_counts.get(pod, 0) + 1

    summary = {
        "workspace": str(workspace),
        "btb_dir": str(btb_dir),
        "project_slug": slug,
        "multi_project": multi_project,
        "discovered_skills": len(skills),
        "pod_counts": pod_counts,
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Initialized BTB state in: {btb_dir} (project: {slug}, multi={multi_project})")
        print(f"Discovered {len(skills)} local skills -> {btb_dir / 'SKILL_REGISTRY.json'}")
        for pod, count in sorted(pod_counts.items()):
            print(f"  - {pod}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
