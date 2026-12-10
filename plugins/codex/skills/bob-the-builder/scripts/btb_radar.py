#!/usr/bin/env python3
"""Discover local skills, MCP configs, CLI readiness, and live skills.sh packages with trust vetting."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import btb_init  # noqa: E402

TRUSTED_OFFICIAL_ORGS = {
    "anthropics",
    "vercel-labs",
    "n8n-io",
    "integromat",
    "microsoft",
    "microsoftdocs",
    "openai",
    "google",
    "google-deepmind",
    "google-labs-code",
    "infisical",
    "trailofbits",
    "aws",
    "supabase",
    "neondatabase",
    "getsentry",
    "cloudflare",
    "github",
    "pbakaus",
    "leonxlnx",
    "mattpocock",
    "czlonkowski",
}

CURATED_ECOSYSTEM: dict[str, list[dict[str, str]]] = {
    "automation_and_integrations": [
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/n8n-skills", "note": "n8n instance MCP + official workflow skills"},
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/zapier", "note": "Zapier 10,000+ app automation"},
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/whenever", "note": "Whenever workflow automation"},
        {"kind": "skills.sh", "id": "n8n-io/skills@n8n-workflow-lifecycle-official", "note": "Official n8n workflow lifecycle & error handling"},
        {"kind": "skills.sh", "id": "czlonkowski/n8n-skills@n8n-workflow-patterns", "note": "High-adoption n8n node & MCP patterns"},
        {"kind": "skills.sh", "id": "integromat/make-skills@make-mcp-reference", "note": "Official Make.com MCP skill reference"},
    ],
    "web_app_or_saas": [
        {"kind": "skills.sh", "id": "pbakaus/impeccable", "note": "Design director craft floor, DESIGN.md, layout/box QA"},
        {"kind": "skills.sh", "id": "leonxlnx/taste-skill@design-taste-frontend", "note": "Design taste dials + headless gate.mjs UI checks"},
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/clerk", "note": "Clerk auth, billing, webhooks & MCP"},
        {"kind": "marketplace", "id": "antigravity-plugins-official/plugin/chrome-devtools-plugin", "note": "Chrome DevTools & Puppeteer audit"},
    ],
    "devops_and_security": [
        {"kind": "mcp", "id": "@infisical/mcp", "note": "Official Infisical MCP server (Infisical/infisical-mcp-server)"},
        {"kind": "skills.sh", "id": "infisical/agent-vault@design", "note": "Infisical agent vault patterns"},
        {"kind": "skills.sh", "id": "trailofbits/skills@insecure-defaults", "note": "Detect insecure fail-open config defaults"},
        {"kind": "skills.sh", "id": "trailofbits/skills@entry-point-analyzer", "note": "Map externally reachable handlers/webhooks"},
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/sonarqube", "note": "Code quality, bugs & leaked-secret verification"},
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/orca-security", "note": "Cloud security alerts, attack paths & CVEs"},
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/harness-antigravity", "note": "CI/CD pipelines & deployment operations"},
    ],
    "engineering_and_meta": [
        {"kind": "marketplace", "id": "antigravity-plugins-partners/plugin/superpowers", "note": "Structured planning, TDD & verification discipline"},
        {"kind": "skills.sh", "id": "mattpocock/skills@handoff", "note": "Zero-duplication session handoff pattern"},
        {"kind": "skills.sh", "id": "anthropics/skills@skill-creator", "note": "Skill creation, eval benchmarking & trigger tuning"},
        {"kind": "skills.sh", "id": "vercel-labs/skills@find-skills", "note": "Open registry skill discovery"},
    ],
}


def inspect_cli_tools() -> dict[str, str | None]:
    """Check availability of common engineering, publishing, and CLI worker binaries."""
    tools = ("python", "node", "npx", "git", "gh", "infisical", "docker", "agy", "codex", "claude", "gemini")
    return {t: shutil.which(t) for t in tools}


def discover_mcp_configs(workspace: Path) -> list[dict[str, Any]]:
    """Inspect standard Antigravity/workspace MCP config files without reading secrets."""
    home = Path.home()
    candidates = [
        workspace / ".mcp.json",
        workspace / "mcp_config.json",
        home / ".gemini" / "config" / "mcp_config.json",
    ]
    for plugin_root in (home / ".gemini" / "config" / "plugins", home / ".gemini" / "antigravity" / "plugins"):
        if plugin_root.is_dir():
            for p in plugin_root.iterdir():
                if p.is_dir() and (p / "mcp_config.json").is_file():
                    candidates.append(p / "mcp_config.json")

    servers: list[dict[str, Any]] = []
    for cfg in candidates:
        if not cfg.is_file():
            continue
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        mcp_map = data.get("mcpServers", {})
        if not isinstance(mcp_map, dict):
            continue
        for name, spec in mcp_map.items():
            if not isinstance(spec, dict):
                continue
            transport = "streamable_http" if (spec.get("url") or spec.get("serverUrl")) else "stdio"
            servers.append(
                {
                    "name": name,
                    "transport": transport,
                    "config_file": str(cfg),
                    "command_or_url": str(spec.get("url") or spec.get("serverUrl") or spec.get("command") or ""),
                }
            )
    return servers


def _parse_installs(raw_count: str) -> int:
    text = raw_count.strip().upper().replace(",", "")
    try:
        if text.endswith("M"):
            return int(float(text[:-1]) * 1_000_000)
        if text.endswith("K"):
            return int(float(text[:-1]) * 1_000)
        return int(float(text))
    except ValueError:
        return 0


def parse_skills_sh_output(stdout: str, limit: int = 15) -> list[dict[str, Any]]:
    """Parse `npx skills find` output and compute deterministic trust tiers."""
    ansi_re = re.compile(r"\x1b\[[0-9;]*m")
    clean = ansi_re.sub("", stdout)
    results: list[dict[str, Any]] = []
    lines = [ln.strip() for ln in clean.splitlines()]

    i = 0
    while i < len(lines) and len(results) < limit:
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[A-Za-z0-9_.:-]+)\s+([0-9.,]+[KkMm]?)\s+installs?$", line)
        if m:
            pkg = m.group(1)
            installs_str = m.group(2)
            installs = _parse_installs(installs_str)
            url = ""
            if i + 1 < len(lines) and "https://skills.sh/" in lines[i + 1]:
                url = lines[i + 1].split("https://", 1)[1].strip()
                url = "https://" + url
                i += 1
            owner = pkg.split("/", 1)[0].lower()
            if owner in TRUSTED_OFFICIAL_ORGS:
                trust = "trusted_official"
            elif installs >= 1000:
                trust = "community_high_adoption"
            else:
                trust = "caution_verify_first"
            results.append(
                {
                    "package": pkg,
                    "owner": owner,
                    "installs_display": installs_str,
                    "installs": installs,
                    "trust_tier": trust,
                    "url": url,
                    "install_command": f"npx skills add {pkg}",
                }
            )
        i += 1
    return results


def search_skills_sh(query: str, limit: int = 12) -> dict[str, Any]:
    """Query skills.sh live via `npx --yes skills find <query>` if npx is available."""
    npx_bin = shutil.which("npx")
    if not npx_bin:
        return {"ok": False, "error": "npx not found on PATH", "results": []}
    try:
        proc = subprocess.run(
            [npx_bin, "--yes", "skills", "find", query],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=25,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {"ok": False, "error": str(exc), "results": []}

    parsed = parse_skills_sh_output(proc.stdout, limit=limit)
    return {
        "ok": proc.returncode == 0,
        "query": query,
        "count": len(parsed),
        "results": parsed,
        "security_note": "Inspect SKILL.md and bundled scripts before trusting or installing third-party skills.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="BTB Skill, MCP, and CLI Readiness Radar.")
    parser.add_argument("--workspace", default=".", help="Workspace root.")
    parser.add_argument("--archetype", default="", help="Optional project archetype for curated ecosystem recommendations.")
    parser.add_argument("--search-remote", action="append", default=[], help="Search skills.sh registry live (repeatable).")
    parser.add_argument("--limit", type=int, default=10, help="Max remote results per query.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    args = parser.parse_args()

    ws = Path(args.workspace).resolve()
    local_skills = btb_init.discover_skills(ws, [])
    mcp_servers = discover_mcp_configs(ws)
    cli_tools = inspect_cli_tools()

    curated: dict[str, list[dict[str, str]]] = {}
    if args.archetype and args.archetype in CURATED_ECOSYSTEM:
        curated[args.archetype] = CURATED_ECOSYSTEM[args.archetype]
        curated["engineering_and_meta"] = CURATED_ECOSYSTEM["engineering_and_meta"]
    else:
        curated = CURATED_ECOSYSTEM

    remote: list[dict[str, Any]] = []
    for query in args.search_remote:
        remote.append(search_skills_sh(query, limit=args.limit))

    payload = {
        "workspace": str(ws),
        "local_skills_count": len(local_skills),
        "local_skills": [{"name": s["name"], "pods": s["pods"], "path": s["path"]} for s in local_skills],
        "mcp_servers": mcp_servers,
        "cli_tools": cli_tools,
        "curated_ecosystem": curated,
        "remote_searches": remote,
    }
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
