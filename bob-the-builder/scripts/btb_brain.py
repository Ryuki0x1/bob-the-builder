#!/usr/bin/env python3
"""Dynamic Brain Forge & SKILL.md Quality Validator for project/product-specific agent brains."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import btb_audit  # noqa: E402
import btb_handoff  # noqa: E402
import btb_init  # noqa: E402

ARCHETYPE_DEFAULT_BRAINS: dict[str, list[str]] = {
    "automation_and_integrations": ["automation-webhook", "devops-security", "research-eval"],
    "web_app_or_saas": ["web-ui", "soft-eng-api", "devops-security", "research-eval"],
    "ai_agent_app": ["soft-eng-api", "web-ui", "devops-security", "research-eval"],
    "backend_api_or_pipeline": ["soft-eng-api", "devops-security", "research-eval"],
    "landing_or_static": ["web-ui", "research-eval"],
    "cli_or_library": ["soft-eng-api", "research-eval"],
    "agent_workspace_or_icm": ["soft-eng-api", "research-eval"],
    "mobile_or_desktop": ["web-ui", "soft-eng-api", "devops-security"],
}


def validate_skill_md(skill_md: Path) -> dict[str, Any]:
    """Validate a SKILL.md against Agent Skills spec and senior-dev trigger/budget rules."""
    errors: list[str] = []
    warnings: list[str] = []

    if not skill_md.is_file():
        return {"path": str(skill_md), "passed": False, "errors": [f"Missing file: {skill_md}"], "warnings": []}

    text = skill_md.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    fm = btb_init.parse_frontmatter(skill_md)

    name = fm.get("name", "").strip()
    desc = fm.get("description", "").strip()

    if not name:
        errors.append("Missing required YAML frontmatter field: 'name'.")
    elif not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", name):
        errors.append(f"Skill name '{name}' must be lowercase hyphenated (kebab-case).")

    if not desc:
        errors.append("Missing required YAML frontmatter field: 'description'.")
    else:
        if len(desc) < 40:
            warnings.append("Description is very short (<40 chars); add explicit trigger keywords.")
        if len(desc) > 1024:
            errors.append(f"Description exceeds 1024-char Agent Skills spec limit ({len(desc)} chars).")
        if re.search(r"\b(I|we|our|my)\b", desc):
            warnings.append("Description should use third-person imperative phrasing rather than first-person.")
        if not any(tok in desc.lower() for tok in ("use when", "use this", "when the user", "whenever", "trigger")):
            warnings.append("Description should state explicit 'Use when...' trigger conditions.")
        if "<" in desc or ">" in desc:
            errors.append("Description must not contain '<' or '>' angle brackets.")

    if len(lines) > 500:
        errors.append(f"SKILL.md is {len(lines)} lines (exceeds 500-line progressive-disclosure limit; move details to references/).")
    elif len(lines) > 250:
        warnings.append(f"SKILL.md is {len(lines)} lines; consider moving bulky checklists into references/ to save context.")

    if not re.search(r"(verif|audit|check|test|\[obs\])", text, re.IGNORECASE):
        warnings.append("Missing explicit verification / self-check gate section.")

    for label, pattern in btb_audit.SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"Potential {label} detected inside SKILL.md.")

    return {
        "path": str(skill_md),
        "name": name,
        "line_count": len(lines),
        "description_chars": len(desc),
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def _load_sector_blueprint(brain_name: str) -> str:
    blueprint = SKILL_ROOT / "references" / "brains" / f"{brain_name}.md"
    if blueprint.is_file():
        return blueprint.read_text(encoding="utf-8", errors="ignore").strip()
    return ""


def forge_project_brain(
    workspace: Path,
    project_slug: str = "",
    extra_brains: list[str] | None = None,
    custom_focus: str = "",
    promote: bool = False,
    promoted_name: str = "",
) -> dict[str, Any]:
    """Synthesize a project-active BRAIN.md and optionally promote a reusable skill + subagent."""
    project_root, slug = btb_handoff.resolve_project_root(workspace, project_slug)
    constraints_file = project_root / "CONSTRAINTS.json"
    constraints: dict[str, Any] = {}
    if constraints_file.is_file():
        try:
            constraints = json.loads(constraints_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            constraints = {}

    project_name = str(constraints.get("project_name") or slug)
    goal = str(constraints.get("goal") or custom_focus or "Deliver production-grade software").strip()
    exec_plan = constraints.get("execution_plan", {})
    archetype = str(exec_plan.get("project_archetype") or "web_app_or_saas")
    selected_brains = list(
        dict.fromkeys(
            [
                *(exec_plan.get("active_brains") or ARCHETYPE_DEFAULT_BRAINS.get(archetype, ["soft-eng-api"])),
                *(extra_brains or []),
            ]
        )
    )
    connectivity = constraints.get("connectivity", {})
    platforms = connectivity.get("platforms", [])
    deploy_target = connectivity.get("deployment_target", "TBD")
    secrets_mgr = constraints.get("security", {}).get("secrets_manager", "infisical")

    now = datetime.now(timezone.utc).isoformat()
    sections = [
        f"# Active Project Brain — {project_name} (`{slug}`)\n",
        f"- **Generated**: {now}",
        f"- **Archetype**: `{archetype}`",
        f"- **Goal**: {goal}",
        f"- **Sector Brains Loaded**: {', '.join(f'`{b}`' for b in selected_brains)}",
        f"- **Secrets Floor**: `{secrets_mgr}` (zero hardcoded secrets; `.env.example` empty placeholders only)",
        f"- **Connectivity**: platforms={platforms or ['none']} | deploy={deploy_target}",
    ]
    if custom_focus.strip():
        sections.append(f"- **Custom Focus**: {custom_focus.strip()}")

    sections.append(
        "\n## Non-Negotiable Production Rules\n"
        "- Verify all external APIs/limits with `[SRC:<url>]` in `02_research/EVIDENCE.md`.\n"
        "- Never report success without fresh `[OBS]` test/audit command output.\n"
        "- Keep integrations config-driven and leave `docs/ARCHITECTURE.md`, `docs/CONFIGURATION.md`, `docs/RUNBOOK.md`, and `docs/SECURITY.md` ready for any capable engineer to customize.\n"
        "- Update `HANDOFF.md` (`btb_handoff.py checkpoint`) after every completed phase.\n"
    )

    for bname in selected_brains:
        content = _load_sector_blueprint(bname)
        if content:
            sections.append(f"\n---\n\n{content}\n")

    brain_md = project_root / "BRAIN.md"
    brain_text = "\n".join(sections)
    brain_md.write_text(brain_text, encoding="utf-8")

    # Sync active_brains back into CONSTRAINTS.json if present
    if constraints_file.is_file() and constraints:
        constraints.setdefault("execution_plan", {})["active_brains"] = selected_brains
        constraints_file.write_text(json.dumps(constraints, indent=2) + "\n", encoding="utf-8")

    result: dict[str, Any] = {
        "project_slug": slug,
        "brain_file": str(brain_md),
        "active_brains": selected_brains,
        "promoted": False,
    }

    if promote:
        skill_slug = btb_init.slugify(promoted_name or f"brain-{slug}")
        if not skill_slug.startswith("brain-"):
            skill_slug = f"brain-{skill_slug}"
        skill_dir = workspace / ".agents" / "skills" / skill_slug
        (skill_dir / "evals").mkdir(parents=True, exist_ok=True)
        (skill_dir / "references").mkdir(parents=True, exist_ok=True)

        desc = (
            f"Use when working on {project_name} ({archetype}) or building with "
            f"{', '.join(platforms or selected_brains)}. Enforces {secrets_mgr} secrets, "
            "verified API contracts, production QA, and employee handoff docs."
        )[:1000]

        skill_body = (
            f"---\n"
            f"name: {skill_slug}\n"
            f"description: >-\n"
            f"  {desc}\n"
            f"---\n\n"
            f"# {project_name} Expert Brain\n\n"
            f"Use this brain instead of generic defaults whenever extending, debugging, or deploying `{project_name}`.\n\n"
            f"## Active Guardrails\n"
            f"- **Sector Brains**: {', '.join(selected_brains)}\n"
            f"- **Secrets Manager**: `{secrets_mgr}`\n"
            f"- **Deployment Target**: `{deploy_target}`\n"
            f"- **Domain Reference**: Read [domain-blueprint.md](references/domain-blueprint.md) before editing integrations or infrastructure.\n\n"
            f"## Verification Before Completion\n"
            f"1. Run project unit/integration tests and record `[OBS]` output.\n"
            f"2. Run `btb_audit.py --workspace . --check-handoff` before shipping.\n"
            f"3. Checkpoint state with `btb_handoff.py checkpoint`.\n"
        )
        skill_md_path = skill_dir / "SKILL.md"
        skill_md_path.write_text(skill_body, encoding="utf-8")
        (skill_dir / "references" / "domain-blueprint.md").write_text(brain_text, encoding="utf-8")
        (skill_dir / "evals" / "evals.json").write_text(
            json.dumps(
                {
                    "skill_name": skill_slug,
                    "evals": [
                        {
                            "id": f"{skill_slug}-happy-path",
                            "prompt": f"Extend {project_name} while preserving {secrets_mgr} secrets and verification gates.",
                            "expected_behaviors": [
                                f"Loads {skill_slug}/SKILL.md and references/domain-blueprint.md",
                                "Runs tests and btb_audit.py with [OBS] verification before reporting done",
                            ],
                        }
                    ],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

        # Also emit matching Antigravity specialist subagent definition
        agent_dir = workspace / ".agents" / "agents"
        agent_dir.mkdir(parents=True, exist_ok=True)
        agent_file = agent_dir / f"{skill_slug}.md"
        agent_file.write_text(
            f"---\nname: {skill_slug}\ndescription: Specialist brain for {project_name} ({archetype}).\n---\n\n"
            f"Read `.agents/skills/{skill_slug}/SKILL.md` and `.btb/` project `HANDOFF.md` + `CONSTRAINTS.json` before acting.\n"
            "Verify every change with `[OBS]` test/audit output.\n",
            encoding="utf-8",
        )

        validation = validate_skill_md(skill_md_path)
        result.update(
            {
                "promoted": True,
                "skill_name": skill_slug,
                "skill_md": str(skill_md_path),
                "agent_file": str(agent_file),
                "validation": validation,
            }
        )

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Forge and validate project/domain BTB brains.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    fg = sub.add_parser("forge", help="Generate active BRAIN.md and optionally promote a reusable skill.")
    fg.add_argument("--workspace", default=".", help="Workspace root.")
    fg.add_argument("--project", default="", help="Project slug (defaults to active project).")
    fg.add_argument("--brain", action="append", default=[], help="Sector brain name (repeatable).")
    fg.add_argument("--focus", default="", help="Extra product/workflow focus.")
    fg.add_argument("--promote", action="store_true", help="Promote into .agents/skills/brain-<slug>/SKILL.md + evals + agent.")
    fg.add_argument("--skill-name", default="", help="Override promoted skill name.")

    val = sub.add_parser("validate", help="Validate a SKILL.md against Agent Skills spec and quality rules.")
    val.add_argument("skill_md", help="Path to SKILL.md")

    args = parser.parse_args()
    if args.cmd == "forge":
        res = forge_project_brain(
            Path(args.workspace).resolve(),
            project_slug=args.project,
            extra_brains=args.brain,
            custom_focus=args.focus,
            promote=args.promote,
            promoted_name=args.skill_name,
        )
        print(json.dumps(res, indent=2))
        return 0
    else:
        res = validate_skill_md(Path(args.skill_md).resolve())
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
