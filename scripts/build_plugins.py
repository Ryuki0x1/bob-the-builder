#!/usr/bin/env python3
"""Build unified multi-harness root plugin manifests and standalone per-agent plugin bundles."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CANONICAL_SKILL = REPO_ROOT / "bob-the-builder"
PLUGINS_DIR = REPO_ROOT / "plugins"

sys.path.insert(0, str(CANONICAL_SKILL / "scripts"))
import btb_agents  # noqa: E402

PLUGIN_NAME = "bob-the-builder"
PLUGIN_VERSION = "5.0.0"
REPO_URL = "https://github.com/Ryuki0x1/bob-the-builder"
AUTHOR = {"name": "Ryuki0x1", "url": "https://github.com/Ryuki0x1"}
DESCRIPTION = (
    "Context-optimized, multi-project autonomous engineering & Brain Forge orchestrator (Phases 0-11) "
    "with Two-Stage Q&A, Skill/MCP radar, n8n/Make automation workflows, Infisical security, "
    "impeccable + taste-skill UI craft, employee handoff docs, and self-improving session handoffs."
)
KEYWORDS = [
    "agent-skills",
    "autonomous-agents",
    "brain-forge",
    "multi-project",
    "n8n-automation",
    "infisical",
    "security",
    "ui-ux",
    "session-handoff",
]


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def sync_skill_tree(target_skills_root: Path) -> None:
    """Copy canonical bob-the-builder skill without __pycache__ into <target_skills_root>/bob-the-builder."""
    dest = target_skills_root / PLUGIN_NAME
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(
        CANONICAL_SKILL,
        dest,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
    )


def write_specialist_agents(target_dir: Path, fmt: str) -> None:
    """Emit specialist BTB subagent definitions from btb_agents.ROLE_CATALOG."""
    target_dir.mkdir(parents=True, exist_ok=True)
    for phase in sorted(btb_agents.ROLE_CATALOG.keys()):
        name, desc, stage, prompt = btb_agents.ROLE_CATALOG[phase]
        body = (
            f"You are `{name}` working exclusively on stage `.btb/{stage}/`.\n\n"
            f"{prompt}\n\n"
            "Rules:\n"
            "- Enforce `.btb/CONSTRAINTS.json` strictly.\n"
            "- Tag verified tool/file outputs `[OBS]` and external URLs `[SRC:<url>]`; never fabricate unverified facts.\n"
        )
        if fmt == "claude_md":
            (target_dir / f"{name}.md").write_text(
                btb_agents.render_markdown_agent(name, desc, body, claude_style=True),
                encoding="utf-8",
            )
        elif fmt == "md":
            (target_dir / f"{name}.md").write_text(
                btb_agents.render_markdown_agent(name, desc, body, claude_style=False),
                encoding="utf-8",
            )
        elif fmt == "codex_toml":
            (target_dir / f"{name}.toml").write_text(
                btb_agents.render_codex_toml(name, desc, body),
                encoding="utf-8",
            )


def build_gemini_context() -> str:
    return """# Bob-the-Builder (BTB) v5 — Standing Memory Anchors

Activate `bob-the-builder` whenever planning, researching, automating (`n8n`/`Make`/webhooks), designing UI, securing, or shipping any software project or multi-project workspace.

## Non-Negotiable Anchors
- **Two-Stage Q&A & "Let BTB Decide"**: Clarify goal, references (`inspired` vs. `clone_with_variations`), accounts, deployment targets, and secrets *before* (Phase 1) and *after* (Phase 3) live research.
- **Infisical & Security Floor**: Default to **Infisical** (`infisical run` / `@infisical/mcp`) for multi-env secrets; enforce HTTPS, raw-body HMAC (`timingSafeEqual`), replay window (`<=300s`), idempotency keys, and `btb_audit.py`. Never hardcode secrets.
- **Multi-Project & Session Handoff**: Externalize state into `.btb/ACTIVE_PROJECTS.json` + `.btb/projects/<slug>/`, keep `<2KB` `HANDOFF.md` current (`btb_handoff.py`), and fold verified lessons into `.btb/FACTS.json`.
- **Skill Radar & Adaptive Brains**: Discover local/Marketplace/`skills.sh` skills (`btb_radar.py`), activate only relevant Tier-2 sector blueprints (`references/brains/*.md`), and forge project brains (`btb_brain.py`). Use `impeccable` + `taste-skill` when UI exists.
- **Senior-Dev Verification & Employee Handoff**: Never claim done without fresh `[OBS]` run output and `[SRC:<url>]` proofs. Ship modular config-driven code + `docs/ARCHITECTURE.md`, `CONFIGURATION.md`, `RUNBOOK.md`, `SECURITY.md`, and `.env.example`.
"""


def build_cursor_mdc() -> str:
    return """---
description: Activate Bob-the-Builder (BTB) v5 multi-project Brain Forge, two-stage Q&A, Skill/MCP radar, n8n/Make automation security, Infisical secrets, impeccable+taste-skill UI craft, and employee handoff workflows.
globs: ""
alwaysApply: false
---

# Bob-the-Builder (BTB) v5 Workflow Trigger

When planning, automating, building, or auditing any project:
1. Load `skills/bob-the-builder/SKILL.md` and run `python skills/bob-the-builder/scripts/btb_init.py --workspace . [--project <slug>]` + `btb_radar.py`.
2. Execute Two-Stage Q&A (Phase 1 before research, Phase 3 after research) with *"Let BTB decide"* on every choice, confirming accounts, deployment targets, and MCP servers.
3. Forge active project brain (`btb_brain.py forge`), enforce Infisical + webhook HMAC/idempotency + `btb_audit.py --check-evidence --check-handoff`, and checkpoint with `btb_handoff.py`.
"""


def build_claude_plugin(root: Path, standalone: bool) -> None:
    write_json(
        root / ".claude-plugin" / "plugin.json",
        {
            "$schema": "https://raw.githubusercontent.com/hesreallyhim/claude-code-json-schema/main/schemas/plugin.schema.json",
            "name": PLUGIN_NAME,
            "version": PLUGIN_VERSION,
            "description": DESCRIPTION,
            "author": {"name": AUTHOR["name"]},
            "repository": REPO_URL,
            "homepage": REPO_URL,
            "license": "Apache-2.0",
            "keywords": KEYWORDS,
        },
    )
    if standalone:
        sync_skill_tree(root / "skills")
        write_specialist_agents(root / "agents", fmt="claude_md")
        (root / "README.md").write_text(
            f"# Bob-the-Builder (BTB) — Claude Code Plugin\n\n"
            f"Install via Claude Code Marketplace from `{REPO_URL}`:\n\n"
            f"```text\n/plugin marketplace add Ryuki0x1/bob-the-builder\n/plugin install bob-the-builder@ryuki0x1-bob-the-builder\n```\n",
            encoding="utf-8",
        )


def build_codex_plugin(root: Path, standalone: bool) -> None:
    manifest = {
        "name": PLUGIN_NAME,
        "version": PLUGIN_VERSION,
        "description": DESCRIPTION,
        "author": {"name": AUTHOR["name"]},
        "skills": "./skills/",
        "interface": {
            "displayName": "Bob-the-Builder (BTB)",
            "shortDescription": "Two-stage Q&A, context-gated end-to-end builder",
            "category": "Developer Tools",
            "capabilities": ["Interactive", "Write", "Read"],
        },
        "extensions": {
            "com.openai": {
                "interface": {
                    "displayName": "Bob-the-Builder (BTB)",
                }
            }
        },
    }
    write_json(root / ".codex-plugin" / "plugin.json", manifest)
    if standalone:
        write_json(root / "plugin.json", manifest)
        sync_skill_tree(root / "skills")
        write_specialist_agents(root / "agents", fmt="codex_toml")
        (root / "README.md").write_text(
            f"# Bob-the-Builder (BTB) — OpenAI Codex Plugin\n\n"
            f"Install directly from GitHub marketplace or copy `plugins/codex/`:\n\n"
            f"```bash\ncodex plugin marketplace add Ryuki0x1/bob-the-builder\ncodex plugin add bob-the-builder@ryuki0x1-plugins\n```\n\n"
            f"- Skill entrypoint: `./skills/bob-the-builder/SKILL.md`\n"
            f"- Subagent TOMLs: `./agents/btb-*.toml`\n",
            encoding="utf-8",
        )


def build_gemini_plugin(root: Path, standalone: bool) -> None:
    write_json(
        root / "gemini-extension.json",
        {
            "$schema": "https://raw.githubusercontent.com/google-gemini/gemini-cli/main/packages/cli/schemas/gemini-extension.json",
            "name": PLUGIN_NAME,
            "version": PLUGIN_VERSION,
            "description": DESCRIPTION,
            "contextFileName": "GEMINI.md",
        },
    )
    (root / "GEMINI.md").write_text(build_gemini_context(), encoding="utf-8")
    if standalone:
        sync_skill_tree(root / "skills")
        write_specialist_agents(root / "agents", fmt="md")
        (root / "README.md").write_text(
            f"# Bob-the-Builder (BTB) — Gemini CLI Extension\n\n"
            f"Install directly from GitHub:\n\n"
            f"```bash\ngemini extensions install {REPO_URL}\n```\n\n"
            f"Or locally from this folder:\n\n"
            f"```bash\ngemini extensions install ./plugins/gemini\n```\n",
            encoding="utf-8",
        )


def build_cursor_plugin(root: Path, standalone: bool) -> None:
    write_json(
        root / ".cursor-plugin" / "plugin.json",
        {
            "name": PLUGIN_NAME,
            "version": PLUGIN_VERSION,
            "description": DESCRIPTION,
            "author": {"name": AUTHOR["name"]},
            "skills": "./skills/",
            "rules": "./rules/",
        },
    )
    if standalone:
        sync_skill_tree(root / "skills")
        rules_dir = root / "rules"
        rules_dir.mkdir(parents=True, exist_ok=True)
        (rules_dir / "bob-the-builder.mdc").write_text(build_cursor_mdc(), encoding="utf-8")
        (root / "README.md").write_text(
            f"# Bob-the-Builder (BTB) — Cursor Plugin\n\n"
            f"Install from `{REPO_URL}` via Cursor Marketplace / GitHub plugin import, or copy `plugins/cursor/skills/` and `plugins/cursor/rules/` into `.cursor/`.\n",
            encoding="utf-8",
        )


def build_root_marketplaces_and_antigravity() -> None:
    # Shared root skills, agents, hooks, and Cursor rules for direct repo-URL installs
    sync_skill_tree(REPO_ROOT / "skills")
    write_specialist_agents(REPO_ROOT / "agents", fmt="claude_md")
    rules_dir = REPO_ROOT / "rules"
    rules_dir.mkdir(parents=True, exist_ok=True)
    (rules_dir / "bob-the-builder.mdc").write_text(build_cursor_mdc(), encoding="utf-8")
    (rules_dir / "AGENTS.md").write_text(build_gemini_context(), encoding="utf-8")

    # Root hooks.json for Antigravity native plugin lifecycle (SessionStart + PostToolUse/PreInvocation loop guard)
    write_json(
        REPO_ROOT / "hooks.json",
        {
            "btb-session-memory": {
                "SessionStart": [
                    {
                        "type": "command",
                        "command": "python -B skills/bob-the-builder/scripts/btb_hook.py",
                        "timeout": 5,
                    }
                ]
            },
            "btb-loop-guard": {
                "PostToolUse": [
                    {
                        "matcher": "*",
                        "hooks": [
                            {
                                "type": "command",
                                "command": "python -B skills/bob-the-builder/scripts/btb_hook.py",
                                "timeout": 5,
                            }
                        ],
                    }
                ],
                "PreInvocation": [
                    {
                        "type": "command",
                        "command": "python -B skills/bob-the-builder/scripts/btb_hook.py",
                        "timeout": 5,
                            }
                ],
            },
        },
    )

    # Claude Code marketplace index
    write_json(
        REPO_ROOT / ".claude-plugin" / "marketplace.json",
        {
            "$schema": "https://raw.githubusercontent.com/hesreallyhim/claude-code-json-schema/main/schemas/marketplace.schema.json",
            "name": "ryuki0x1-bob-the-builder",
            "version": PLUGIN_VERSION,
            "description": "Bob-the-Builder (BTB) autonomous software engineering orchestrator plugin.",
            "owner": {"name": AUTHOR["name"]},
            "plugins": [
                {
                    "name": PLUGIN_NAME,
                    "version": PLUGIN_VERSION,
                    "description": DESCRIPTION,
                    "source": "./plugins/claude",
                }
            ],
        },
    )

    # Codex marketplace index
    write_json(
        REPO_ROOT / ".agents" / "plugins" / "marketplace.json",
        {
            "name": "ryuki0x1-plugins",
            "description": "Curated Bob-the-Builder (BTB) plugin for OpenAI Codex.",
            "plugins": [
                {
                    "name": PLUGIN_NAME,
                    "source": {"source": "local", "path": "./plugins/codex"},
                    "policy": {"installation": "AVAILABLE", "authentication": "ON_USE"},
                    "category": "Developer Tools",
                }
            ],
        },
    )

    # Cursor marketplace index
    write_json(
        REPO_ROOT / ".cursor-plugin" / "marketplace.json",
        {
            "name": "ryuki0x1-cursor-plugins",
            "owner": {"name": AUTHOR["name"]},
            "plugins": [
                {
                    "name": PLUGIN_NAME,
                    "version": PLUGIN_VERSION,
                    "path": "./plugins/cursor",
                }
            ],
        },
    )

    # Antigravity native plugin manifest (isolated in .antigravity-plugin/ so root plugin.json doesn't collide)
    write_json(
        REPO_ROOT / ".antigravity-plugin" / "plugin.json",
        {
            "name": PLUGIN_NAME,
            "displayName": "Bob-the-Builder (BTB)",
            "version": PLUGIN_VERSION,
            "description": DESCRIPTION,
            "author": AUTHOR,
            "homepage": REPO_URL,
            "repository": REPO_URL,
            "logo": "assets/btb-icon.svg",
            "suggestedPrompts": [
                "Use bob-the-builder to research, clarify constraints and accounts, and build an n8n/Make automation with Infisical and HMAC webhooks",
                "Use bob-the-builder to build a $0 free-tier web app with impeccable + taste-skill UI and employee handoff docs",
                "Use bob-the-builder to manage multiple projects in this chat, forge expert brains, and preserve session handoffs",
            ],
        },
    )
    agy_icon = REPO_ROOT / "assets" / "btb-icon.svg"
    shutil.copy2(CANONICAL_SKILL / "assets" / "btb-icon.svg", agy_icon)


def main() -> int:
    # Build unified root manifests
    build_claude_plugin(REPO_ROOT, standalone=False)
    build_codex_plugin(REPO_ROOT, standalone=False)
    build_gemini_plugin(REPO_ROOT, standalone=False)
    build_cursor_plugin(REPO_ROOT, standalone=False)
    build_root_marketplaces_and_antigravity()

    # Build standalone per-agent plugin bundles under plugins/{claude,codex,gemini,cursor}
    build_claude_plugin(PLUGINS_DIR / "claude", standalone=True)
    build_codex_plugin(PLUGINS_DIR / "codex", standalone=True)
    build_gemini_plugin(PLUGINS_DIR / "gemini", standalone=True)
    build_cursor_plugin(PLUGINS_DIR / "cursor", standalone=True)

    print("Built unified root manifests and standalone plugins/{claude,codex,gemini,cursor} bundles.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
