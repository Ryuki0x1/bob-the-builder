#!/usr/bin/env python3
"""Deterministic BTB audit gate: constraints, secrets, automation security, employee handoff, and README checks."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import btb_handoff  # noqa: E402

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "dist",
    "build",
    ".next",
    ".nuxt",
}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Generic Live Secret Key", re.compile(r"\bsk-(?:live|proj|ant)-[A-Za-z0-9_-]{16,}\b")),
    ("Stripe Secret Key", re.compile(r"\bsk_live_[0-9a-zA-Z]{16,}\b")),
    ("Infisical Service Token", re.compile(r"\bst\.[0-9a-f]{24,}\.[0-9a-f]{24,}\b")),
    ("Hardcoded Bearer Secret", re.compile(r"""["']Bearer\s+[A-Za-z0-9._-]{20,}["']""")),
]

REQUIRED_CONSTRAINT_KEYS = {
    "schema_version",
    "project_name",
    "goal",
    "user_experience_level",
    "orchestration",
    "execution_plan",
    "budget",
    "references",
    "constraints",
    "security",
    "demo",
    "publish",
}

VALID_ARCHETYPES = {
    "cli_or_library",
    "backend_api_or_pipeline",
    "web_app_or_saas",
    "ai_agent_app",
    "landing_or_static",
    "agent_workspace_or_icm",
    "mobile_or_desktop",
    "automation_and_integrations",
}

HANDOFF_REQUIRED_DOCS = (
    "docs/ARCHITECTURE.md",
    "docs/CONFIGURATION.md",
    "docs/RUNBOOK.md",
    "docs/SECURITY.md",
)


def validate_constraints(constraints_path: Path) -> tuple[dict[str, Any] | None, list[str], list[str]]:
    """Validate .btb/CONSTRAINTS.json structure and completeness."""
    errors: list[str] = []
    warnings: list[str] = []

    if not constraints_path.is_file():
        warnings.append("Missing CONSTRAINTS.json (expected during Phase 1+; required before publish).")
        return None, errors, warnings

    try:
        data = json.loads(constraints_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, [f"Invalid JSON in {constraints_path.name}: {exc}"], warnings

    missing = sorted(REQUIRED_CONSTRAINT_KEYS - set(data.keys()))
    if missing:
        errors.append(f"CONSTRAINTS.json missing required keys: {', '.join(missing)}")

    schema_ver = str(data.get("schema_version", ""))
    if schema_ver not in {"4.0", "5.0"}:
        errors.append(f"Unsupported schema_version '{schema_ver}' (expected '4.0' or '5.0').")

    goal = str(data.get("goal", "")).strip()
    if not goal or goal.startswith("TBD"):
        errors.append("CONSTRAINTS.json 'goal' is still unset/TBD.")

    budget_mode = data.get("budget", {}).get("mode")
    if budget_mode not in {"free_tier_only", "capped", "flexible"}:
        errors.append(f"Invalid budget.mode '{budget_mode}'.")

    pub_mode = data.get("publish", {}).get("publish_mode")
    if pub_mode not in {"confirm", "auto", "local_only"}:
        errors.append(f"Invalid publish.publish_mode '{pub_mode}'.")

    sec_mgr = data.get("security", {}).get("secrets_manager")
    if sec_mgr not in {"infisical", "platform_native", "local_env_only", "none_needed"}:
        errors.append(f"Invalid security.secrets_manager '{sec_mgr}'.")

    demo_fmt = data.get("demo", {}).get("format")
    if demo_fmt not in {"none", "product_video", "interactive_explainer", "terminal_walkthrough", "screenshots_and_gif"}:
        errors.append(f"Invalid demo.format '{demo_fmt}'.")

    orch = data.get("orchestration", {})
    if orch.get("mode") not in {"in_chat_subagents", "swarm", "cli_multi", "sequential"}:
        errors.append(f"Invalid orchestration.mode '{orch.get('mode')}'.")
    if orch.get("cli_provider") not in {"agy", "codex", "claude", "gemini", "auto", "none"}:
        errors.append(f"Invalid orchestration.cli_provider '{orch.get('cli_provider')}'.")
    if not isinstance(orch.get("auto_scaffold_agents"), bool):
        errors.append("orchestration.auto_scaffold_agents must be a boolean.")
    if orch.get("decision_owner") not in {"user", "btb_auto_with_confirm", "btb_auto"}:
        errors.append(f"Invalid orchestration.decision_owner '{orch.get('decision_owner')}'.")

    exec_plan = data.get("execution_plan", {})
    archetype = exec_plan.get("project_archetype")
    if archetype not in VALID_ARCHETYPES:
        errors.append(f"Invalid execution_plan.project_archetype '{archetype}'.")
    active_phases = exec_plan.get("active_phases")
    if not isinstance(active_phases, list) or not all(isinstance(p, int) and 0 <= p <= 11 for p in active_phases):
        errors.append("execution_plan.active_phases must be a list of phase numbers (0-11).")
    if not isinstance(exec_plan.get("selected_skills"), list):
        errors.append("execution_plan.selected_skills must be a list.")
    if not isinstance(exec_plan.get("skipped"), list):
        errors.append("execution_plan.skipped must be a list.")

    for idx, ref in enumerate(data.get("references", [])):
        fid = ref.get("fidelity")
        if fid not in {"inspired", "clone_with_variations"}:
            errors.append(f"references[{idx}] missing valid fidelity ('inspired' or 'clone_with_variations').")

    return data, errors, warnings


def scan_secrets(workspace: Path) -> tuple[list[str], list[str]]:
    """Scan workspace files for hardcoded credentials and unprotected .env files."""
    errors: list[str] = []
    warnings: list[str] = []

    for path in workspace.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue

        rel = path.relative_to(workspace).as_posix()
        if path.name == ".env" or (path.name.startswith(".env.") and not path.name.endswith((".example", ".template", ".sample"))):
            warnings.append(f"Local env file present: {rel} (ensure it is gitignored and never pushed).")

        if path.stat().st_size > 1_000_000:
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"Potential {label} found in {rel}")

    return errors, warnings


def check_banned_tools(workspace: Path, constraints: dict[str, Any] | None) -> list[str]:
    """Check common dependency manifests against constraints.banned_tools."""
    if not constraints:
        return []
    banned = [str(b).strip().lower() for b in constraints.get("constraints", {}).get("banned_tools", []) if str(b).strip()]
    if not banned:
        return []

    errors: list[str] = []
    manifests = [
        workspace / "package.json",
        workspace / "requirements.txt",
        workspace / "pyproject.toml",
        workspace / "Cargo.toml",
        workspace / "go.mod",
    ]
    for manifest in manifests:
        if not manifest.is_file():
            continue
        content = manifest.read_text(encoding="utf-8", errors="ignore").lower()
        for tool in banned:
            if re.search(rf"(?<![a-z0-9_-]){re.escape(tool)}(?![a-z0-9_-])", content):
                errors.append(f"Banned tool '{tool}' referenced in {manifest.relative_to(workspace).as_posix()}")
    return errors


def check_readme(workspace: Path) -> tuple[list[str], list[str]]:
    """Verify README.md exists, is substantive, and has valid local relative links."""
    errors: list[str] = []
    warnings: list[str] = []
    readme = workspace / "README.md"
    if not readme.is_file():
        errors.append("Missing README.md at repository root.")
        return errors, warnings

    text = readme.read_text(encoding="utf-8", errors="ignore")
    if len(text.strip()) < 120:
        errors.append("README.md is too short (<120 chars) to document the project.")

    if "```mermaid" not in text.lower() and ".svg" not in text.lower():
        warnings.append("README.md has no Mermaid diagram or SVG visual yet.")

    for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)|\[[^\]]+\]\(([^)]+)\)", text):
        target = (match.group(1) or match.group(2) or "").strip()
        if not target or target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        clean_target = target.split("#", 1)[0].split("?", 1)[0]
        if clean_target and not (workspace / clean_target).exists():
            errors.append(f"Broken relative link in README.md: {target}")

    return errors, warnings


def check_evidence_and_traceability(project_root: Path) -> list[str]:
    """Fail if unverified claims or pending traceability rows remain when evidence checks run."""
    errors: list[str] = []
    if not project_root.is_dir():
        return errors

    for rel in (
        "02_research/EVIDENCE.md",
        "04_contract_critic/SPEC.md",
        "04_contract_critic/TRACEABILITY.md",
        "05_architecture/ARCHITECTURE.md",
    ):
        fpath = project_root / rel
        if not fpath.is_file():
            continue
        text = fpath.read_text(encoding="utf-8", errors="ignore")
        if "[UNVERIFIED]" in text:
            errors.append(f"Unresolved [UNVERIFIED] claim in {rel}")
        if rel.endswith("TRACEABILITY.md") and re.search(r"\|\s*PENDING\s*\|", text):
            errors.append("Unclosed PENDING row(s) in 04_contract_critic/TRACEABILITY.md")
    return errors


def check_automation_security(workspace: Path) -> tuple[list[str], list[str]]:
    """Audit n8n/Make workflow JSONs and webhook handlers for HMAC, replay, and idempotency guards."""
    errors: list[str] = []
    warnings: list[str] = []

    webhook_files: list[Path] = []
    for path in workspace.rglob("*"):
        if any(part in SKIP_DIRS or part == ".btb" or part == "tests" for part in path.parts):
            continue
        if not path.is_file() or path.stat().st_size > 1_000_000:
            continue
        if path.suffix.lower() not in {".py", ".js", ".ts", ".mjs", ".cjs", ".json"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        lower = text.lower()
        is_n8n_webhook = '"n8n-nodes-base.webhook"' in lower
        is_code_webhook = path.suffix.lower() != ".json" and ("webhook" in path.name.lower() or "/webhook" in lower)
        if is_n8n_webhook or is_code_webhook:
            webhook_files.append(path)

    for wpath in webhook_files:
        rel = wpath.relative_to(workspace).as_posix()
        text = wpath.read_text(encoding="utf-8", errors="ignore").lower()
        has_hmac = any(k in text for k in ("hmac", "timingsafeequal", "compare_digest", "x-hub-signature", "x-signature", "stripe-signature"))
        has_replay = any(k in text for k in ("x-timestamp", "timestamp", "replay", "nonce", "tolerance"))
        has_idemp = any(k in text for k in ("idempoten", "event_id", "dedup", "delivery_id", "x-request-id"))
        if not has_hmac:
            errors.append(f"Webhook handler/workflow missing HMAC signature verification: {rel}")
        if not has_replay:
            warnings.append(f"Webhook handler/workflow missing timestamp replay check: {rel}")
        if not has_idemp:
            warnings.append(f"Webhook handler/workflow missing idempotency key deduplication: {rel}")

    return errors, warnings


def check_employee_handoff(workspace: Path, enforce_errors: bool = True) -> tuple[list[str], list[str]]:
    """Verify the Employee Handoff Pack (docs/ARCHITECTURE.md, CONFIGURATION.md, RUNBOOK.md, SECURITY.md, .env.example)."""
    errors: list[str] = []
    warnings: list[str] = []

    targets = [".env.example", *HANDOFF_REQUIRED_DOCS]
    for rel in targets:
        fpath = workspace / rel
        if not fpath.is_file():
            msg = f"Missing Employee Handoff file: {rel}"
            (errors if enforce_errors else warnings).append(msg)
            continue
        if rel != ".env.example" and len(fpath.read_text(encoding="utf-8", errors="ignore").strip()) < 60:
            msg = f"Employee Handoff doc is incomplete (<60 chars): {rel}"
            (errors if enforce_errors else warnings).append(msg)

    return errors, warnings


def run_audit(
    workspace: Path,
    pre_publish: bool,
    strict_clean: bool,
    check_evidence: bool = False,
    project: str = "",
    check_automation: bool = False,
    check_handoff: bool = False,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    project_root, _ = btb_handoff.resolve_project_root(workspace, project)
    constraints_file = project_root / "CONSTRAINTS.json"
    constraints, c_errs, c_warns = validate_constraints(constraints_file)
    if not constraints_file.is_file() and strict_clean:
        c_warns = []
    errors.extend(c_errs)
    warnings.extend(c_warns)

    s_errs, s_warns = scan_secrets(workspace)
    errors.extend(s_errs)
    warnings.extend(s_warns)

    errors.extend(check_banned_tools(workspace, constraints))

    if check_evidence:
        errors.extend(check_evidence_and_traceability(project_root))

    archetype = (constraints or {}).get("execution_plan", {}).get("project_archetype", "")
    if check_automation or archetype == "automation_and_integrations":
        a_errs, a_warns = check_automation_security(workspace)
        errors.extend(a_errs)
        warnings.extend(a_warns)

    handoff_opt = (constraints or {}).get("handoff", {}).get("employee_handoff_pack", False)
    if check_handoff or (pre_publish and handoff_opt):
        h_errs, h_warns = check_employee_handoff(workspace, enforce_errors=check_handoff)
        errors.extend(h_errs)
        warnings.extend(h_warns)

    if pre_publish:
        r_errs, r_warns = check_readme(workspace)
        errors.extend(r_errs)
        warnings.extend(r_warns)

        for scratch in (".btb", ".archify"):
            if (workspace / scratch).exists():
                msg = f"Scratch directory '{scratch}/' still present (run btb_sanitize.py --apply before pushing)."
                if strict_clean:
                    errors.append(msg)
                else:
                    warnings.append(msg)

    return {
        "workspace": str(workspace),
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run BTB deterministic verification audit.")
    parser.add_argument("--workspace", default=".", help="Workspace root to audit.")
    parser.add_argument("--project", default="", help="Optional project slug for multi-project .btb/.")
    parser.add_argument("--pre-publish", action="store_true", help="Include README and scratch-dir checks.")
    parser.add_argument("--strict-clean", action="store_true", help="Fail if .btb/ or .archify/ remain.")
    parser.add_argument("--check-evidence", action="store_true", help="Fail on [UNVERIFIED] claims or PENDING traceability rows.")
    parser.add_argument("--check-automation", action="store_true", help="Audit webhook handlers & workflows for HMAC, replay & idempotency.")
    parser.add_argument("--check-handoff", action="store_true", help="Require Employee Handoff Pack docs and .env.example.")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    args = parser.parse_args()

    report = run_audit(
        Path(args.workspace).resolve(),
        args.pre_publish,
        args.strict_clean,
        args.check_evidence,
        project=args.project,
        check_automation=args.check_automation,
        check_handoff=args.check_handoff,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        print(f"BTB Audit: {status} ({len(report['errors'])} errors, {len(report['warnings'])} warnings)")
        for err in report["errors"]:
            print(f"  [ERROR] {err}")
        for warn in report["warnings"]:
            print(f"  [WARN]  {warn}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
