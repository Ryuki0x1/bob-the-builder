"""Unit and validation tests for Bob-the-Builder (BTB) v5 skill scripts and multi-harness bundles."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "bob-the-builder"
SCRIPTS_DIR = SKILL_DIR / "scripts"
ROOT_SCRIPTS_DIR = REPO_ROOT / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(ROOT_SCRIPTS_DIR))

import btb_agents  # noqa: E402
import btb_audit  # noqa: E402
import btb_banner  # noqa: E402
import btb_brain  # noqa: E402
import btb_handoff  # noqa: E402
import btb_hook  # noqa: E402
import btb_init  # noqa: E402
import btb_radar  # noqa: E402
import btb_sanitize  # noqa: E402
import btb_spawn  # noqa: E402
import install_skill  # noqa: E402


class TestBTBPackage(unittest.TestCase):
    def test_skill_frontmatter_and_layout(self) -> None:
        skill_md = SKILL_DIR / "SKILL.md"
        self.assertTrue(skill_md.is_file())
        lines = skill_md.read_text(encoding="utf-8").splitlines()
        self.assertLess(len(lines), 500)

        fm = btb_init.parse_frontmatter(skill_md)
        self.assertEqual(fm.get("name"), "bob-the-builder")
        self.assertTrue(len(fm.get("description", "")) > 40)
        self.assertNotIn("<", fm["description"])
        self.assertNotIn(">", fm["description"])

        val = btb_brain.validate_skill_md(skill_md)
        self.assertTrue(val["passed"], val["errors"])

        for rel in (
            "assets/constraints.schema.json",
            "assets/btb-icon.svg",
            "agents/openai.yaml",
            "references/orchestration-and-subagents.md",
            "references/context-selection.md",
            "references/research-methodology.md",
            "references/discovery-and-free-tier.md",
            "references/qa-verification.md",
            "references/security-and-secrets.md",
            "references/product-demo-guide.md",
            "references/pod-routing.md",
            "references/ui-premium-craft.md",
            "references/github-publisher.md",
            "references/harness-adapters.md",
            "references/session-optimization.md",
            "references/brain-forge.md",
            "references/brains/automation-webhook.md",
            "references/brains/web-ui.md",
            "references/brains/soft-eng-api.md",
            "references/brains/devops-security.md",
            "references/brains/research-eval.md",
        ):
            self.assertTrue((SKILL_DIR / rel).is_file(), f"Missing {rel}")

    def test_init_discovers_skills_and_scaffolds_btb(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws = root / "project"
            ws.mkdir()
            extra_skills = root / "custom-skills"
            (extra_skills / "grilling").mkdir(parents=True)
            (extra_skills / "grilling" / "SKILL.md").write_text(
                "---\nname: grilling\ndescription: Interview the user.\n---\nBody\n",
                encoding="utf-8",
            )
            # Nested depth-2 skill pack discovery
            (extra_skills / "n8n-pack" / "n8n-webhooks").mkdir(parents=True)
            (extra_skills / "n8n-pack" / "n8n-webhooks" / "SKILL.md").write_text(
                "---\nname: n8n-webhooks\ndescription: Use when building n8n webhook flows.\n---\nBody\n",
                encoding="utf-8",
            )

            found = btb_init.discover_skills(ws, [extra_skills])
            names = {s["name"]: s for s in found}
            self.assertIn("grilling", names)
            self.assertIn("n8n-webhooks", names)
            self.assertIn("pod_1_discovery_arch", names["grilling"]["pods"])
            self.assertIn("pod_0_automation_devops", names["n8n-webhooks"]["pods"])
            self.assertIn("pod_3_ui_ux", btb_init.classify_pods("impeccable", "Frontend layout craft audit"))

            btb_dir = btb_init.scaffold_btb_dir(ws, "DemoApp", found)
            self.assertTrue((btb_dir / "CONSTRAINTS.json").is_file())
            self.assertTrue((btb_dir / "ACTIVE_PROJECTS.json").is_file())
            self.assertTrue((btb_dir / "STATE.json").is_file())
            self.assertTrue((btb_dir / "HANDOFF.md").is_file())
            self.assertTrue((btb_dir / "FACTS.json").is_file())
            self.assertTrue((btb_dir / "LESSONS.jsonl").is_file())
            self.assertTrue((btb_dir / "CONTEXT.md").is_file())
            self.assertTrue((btb_dir / "01_intake_qna" / "CONTEXT.md").is_file())
            self.assertTrue((btb_dir / "02_research" / "EVIDENCE.md").is_file())
            self.assertTrue((btb_dir / "04_contract_critic" / "TRACEABILITY.md").is_file())
            self.assertTrue((btb_dir / "05_architecture" / "DECISIONS.md").is_file())
            self.assertTrue((btb_dir / "11_release" / "CONTEXT.md").is_file())
            self.assertTrue((btb_dir / "SKILL_REGISTRY.json").is_file())

    def test_multi_project_isolation_and_handoff_redaction_and_folding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            btb_init.scaffold_btb_dir(
                ws,
                "Lead Bot",
                [],
                project_slug="lead-bot",
                multi_project=True,
                archetype="automation_and_integrations",
                brains=["automation-webhook", "devops-security"],
            )
            btb_init.scaffold_btb_dir(
                ws,
                "Admin SaaS",
                [],
                project_slug="admin-saas",
                multi_project=True,
                archetype="web_app_or_saas",
                brains=["web-ui", "soft-eng-api"],
            )

            idx = json.loads((ws / ".btb" / "ACTIVE_PROJECTS.json").read_text(encoding="utf-8"))
            self.assertIn("lead-bot", idx["projects"])
            self.assertIn("admin-saas", idx["projects"])
            self.assertEqual(idx["active_project"], "admin-saas")

            # Checkpoint lead-bot with secret-like text and verify redaction + 2KB cap
            cp = btb_handoff.checkpoint_handoff(
                ws,
                project_slug="lead-bot",
                phase=6,
                status="in_progress",
                summary="Wired webhook with token ghp_" + ("Z" * 30),
                next_action="Run integration tests on webhook",
                decisions=["Use Infisical for webhook HMAC secret"],
                suggested_skills=["n8n-workflow-lifecycle-official"],
                touched_files=["workflows/lead.json"],
            )
            handoff_text = Path(cp["handoff_file"]).read_text(encoding="utf-8")
            self.assertIn("[REDACTED_GITHUB_TOKEN]", handoff_text)
            self.assertNotIn("ghp_", handoff_text)
            self.assertLessEqual(cp["bytes"], 2048)

            # Verify lesson folding & contradiction pruning
            btb_handoff.log_lesson(ws, "test-runner", "Always run python -B -m unittest")
            btb_handoff.log_lesson(ws, "test-runner", "Always run python -B -m unittest")
            btb_handoff.log_lesson(ws, "old-flag", "Use --legacy")
            btb_handoff.log_lesson(ws, "old-flag", "Deprecated", status="contradicted")
            fold = btb_handoff.fold_lessons(ws, min_confirmations=2)
            self.assertEqual(fold["promoted_count"], 1)
            self.assertEqual(fold["contradicted_pruned"], 1)

    def test_brain_forge_promote_and_skill_validator(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            btb_init.scaffold_btb_dir(
                ws,
                "Webhook Sync",
                [],
                project_slug="webhook-sync",
                multi_project=True,
                archetype="automation_and_integrations",
            )
            constraints_path = ws / ".btb" / "projects" / "webhook-sync" / "CONSTRAINTS.json"
            data = json.loads(constraints_path.read_text(encoding="utf-8"))
            data["goal"] = "Sync Shopify orders into n8n with HMAC verification"
            data["connectivity"]["platforms"] = ["n8n", "shopify"]
            constraints_path.write_text(json.dumps(data), encoding="utf-8")

            res = btb_brain.forge_project_brain(
                ws,
                project_slug="webhook-sync",
                custom_focus="Shopify order webhook + n8n + Infisical",
                promote=True,
            )
            self.assertTrue(Path(res["brain_file"]).is_file())
            self.assertTrue(res["promoted"])
            self.assertTrue(Path(res["skill_md"]).is_file())
            self.assertTrue(Path(res["agent_file"]).is_file())
            self.assertTrue(res["validation"]["passed"], res["validation"]["errors"])
            brain_body = Path(res["brain_file"]).read_text(encoding="utf-8")
            self.assertIn("Raw-Body HMAC Signature Verification", brain_body)

            # Negative validation check
            bad_skill = ws / "bad" / "SKILL.md"
            bad_skill.parent.mkdir()
            bad_skill.write_text("---\nname: BadName\ndescription: Short\n---\nNo checks\n", encoding="utf-8")
            bad_val = btb_brain.validate_skill_md(bad_skill)
            self.assertFalse(bad_val["passed"])

    def test_hook_session_start_and_loop_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            # Non-BTB workspace must return empty dict cleanly
            self.assertEqual(btb_hook.handle_hook_event({"hookEventName": "SessionStart", "cwd": str(ws)}), {})

            btb_init.scaffold_btb_dir(ws, "HookApp", [])
            btb_handoff.log_lesson(ws, "win-python", "Use python rather than python3 on Windows")
            btb_handoff.log_lesson(ws, "win-python", "Use python rather than python3 on Windows")
            btb_handoff.fold_lessons(ws, min_confirmations=2)

            start_res = btb_hook.handle_hook_event({"hookEventName": "SessionStart", "cwd": str(ws)})
            self.assertIn("injectSteps", start_res)
            msg = start_res["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("win-python", msg)

            # 3 identical consecutive failures trigger PreInvocation Loop Guard
            for _ in range(3):
                btb_hook.handle_hook_event(
                    {
                        "hookEventName": "PostToolUse",
                        "cwd": str(ws),
                        "conversationId": "c1",
                        "toolCall": {"name": "run_command", "args": {"CommandLine": "npm test"}},
                        "error": "exit status 1",
                    }
                )
            guard = btb_hook.handle_hook_event(
                {"hookEventName": "PreInvocation", "cwd": str(ws), "conversationId": "c1"}
            )
            self.assertIn("injectSteps", guard)
            self.assertIn("BTB Loop Guard", guard["injectSteps"][0]["systemMessage"]["systemMessage"])
            # Subsequent PreInvocation clears alert once surfaced
            self.assertEqual(
                btb_hook.handle_hook_event({"hookEventName": "PreInvocation", "cwd": str(ws), "conversationId": "c1"}),
                {},
            )

    def test_radar_parses_skills_sh_and_trust_tiers(self) -> None:
        sample = (
            "n8n-io/skills@n8n-workflow-lifecycle-official 3.5K installs\n"
            "└ https://skills.sh/n8n-io/skills/n8n-workflow-lifecycle-official\n\n"
            "random-user/tiny-pack@demo 12 installs\n"
            "└ https://skills.sh/random-user/tiny-pack/demo\n"
        )
        parsed = btb_radar.parse_skills_sh_output(sample)
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0]["trust_tier"], "trusted_official")
        self.assertEqual(parsed[0]["installs"], 3500)
        self.assertEqual(parsed[1]["trust_tier"], "caution_verify_first")

    def test_audit_catches_secrets_banned_tools_automation_and_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            btb_init.scaffold_btb_dir(ws, "SecureApp", [])
            constraints_path = ws / ".btb" / "CONSTRAINTS.json"
            data = json.loads(constraints_path.read_text(encoding="utf-8"))
            data["goal"] = "Build an offline CLI tool"
            data["constraints"]["banned_tools"] = ["firebase"]
            constraints_path.write_text(json.dumps(data), encoding="utf-8")

            clean_report = btb_audit.run_audit(ws, pre_publish=False, strict_clean=False)
            self.assertTrue(clean_report["passed"], clean_report["errors"])

            (ws / "package.json").write_text('{"dependencies":{"firebase":"^10.0.0"}}', encoding="utf-8")
            (ws / "config.py").write_text(
                'TOKEN = "ghp_' + ("A" * 36) + '"\n'
                'INF = "st.' + ("a" * 24) + "." + ("b" * 24) + '"\n',
                encoding="utf-8",
            )
            (ws / "src").mkdir()
            (ws / "src" / "webhook.ts").write_text("export function handleWebhook(req: any) { return 200; }\n", encoding="utf-8")

            bad_report = btb_audit.run_audit(
                ws, pre_publish=False, strict_clean=False, check_automation=True, check_handoff=True
            )
            self.assertFalse(bad_report["passed"])
            joined = "\n".join(bad_report["errors"])
            self.assertIn("Banned tool 'firebase'", joined)
            self.assertIn("GitHub Token", joined)
            self.assertIn("Infisical Service Token", joined)
            self.assertIn("missing HMAC signature verification", joined)
            self.assertIn("Missing Employee Handoff file: docs/ARCHITECTURE.md", joined)

    def test_audit_catches_unverified_claims_and_pending_traceability(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            btb_init.scaffold_btb_dir(ws, "VerifiedApp", [])
            constraints_path = ws / ".btb" / "CONSTRAINTS.json"
            data = json.loads(constraints_path.read_text(encoding="utf-8"))
            data["goal"] = "Build verified CLI"
            data["execution_plan"]["project_archetype"] = "cli_or_library"
            constraints_path.write_text(json.dumps(data), encoding="utf-8")

            (ws / ".btb" / "02_research" / "EVIDENCE.md").write_text(
                "| 2026-12-06 | Quota | TBD | [UNVERIFIED] |\n", encoding="utf-8"
            )
            (ws / ".btb" / "04_contract_critic" / "TRACEABILITY.md").write_text(
                "| REQ-01 | Parse CSV | pytest | PENDING | |\n", encoding="utf-8"
            )

            ev_report = btb_audit.run_audit(
                ws, pre_publish=False, strict_clean=False, check_evidence=True
            )
            self.assertFalse(ev_report["passed"])
            joined = "\n".join(ev_report["errors"])
            self.assertIn("[UNVERIFIED]", joined)
            self.assertIn("PENDING", joined)

    def test_agents_scaffold_for_active_phases_and_cleanup_on_sanitize(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            btb_init.scaffold_btb_dir(ws, "AgentsApp", [])
            created = btb_agents.scaffold_agents(ws, "all", [2, 6, 7])
            self.assertTrue((ws / ".agents" / "agents" / "btb-researcher.md").is_file())
            self.assertTrue((ws / ".codex" / "agents" / "btb-builder.toml").is_file())
            self.assertTrue((ws / ".claude" / "agents" / "btb-qa.md").is_file())
            self.assertFalse((ws / ".agents" / "agents" / "btb-designer.md").exists())
            self.assertEqual(len(created), 9)

            user_agent = ws / ".agents" / "agents" / "custom-user.md"
            user_agent.write_text("keep me", encoding="utf-8")
            btb_sanitize.sanitize_workspace(ws, apply=True)
            self.assertFalse((ws / ".agents" / "agents" / "btb-researcher.md").exists())
            self.assertTrue(user_agent.is_file())

    def test_cli_spawn_command_builders_and_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            for cli in ("agy", "codex", "claude", "gemini"):
                res = btb_spawn.run_worker_task(
                    ws,
                    cli,
                    cli,
                    {"role": "btb-qa", "stage": "07_qa", "prompt": "Run tests."},
                    dry_run=True,
                )
                self.assertEqual(res["exit_code"], 0)
                self.assertEqual(res["mode"], "dry_run")
                cmd = res["command"]
                self.assertEqual(cmd[0], cli)
                if cli == "codex":
                    self.assertIn("exec", cmd)
                    self.assertIn("--json", cmd)
                else:
                    self.assertIn("-p", cmd)

    def test_sanitize_preserves_project_files_and_optional_memory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "package.json").write_text('{"name":"app"}', encoding="utf-8")
            (ws / "Dockerfile").write_text("FROM node:22\n", encoding="utf-8")
            (ws / ".env.example").write_text("API_KEY=\n", encoding="utf-8")
            (ws / "docs").mkdir()
            (ws / "docs" / "RUNBOOK.md").write_text("# Runbook\nKeep me.\n", encoding="utf-8")
            (ws / ".btb").mkdir()
            (ws / ".btb" / "CONSTRAINTS.json").write_text("{}", encoding="utf-8")
            (ws / ".btb" / ".hook_state.json").write_text("{}", encoding="utf-8")
            (ws / "debug.log").write_text("trace\n", encoding="utf-8")

            # keep_memory=True retains .btb/ while removing .hook_state.json and logs
            btb_sanitize.sanitize_workspace(ws, apply=True, keep_memory=True)
            self.assertTrue((ws / ".btb" / "CONSTRAINTS.json").is_file())
            self.assertFalse((ws / ".btb" / ".hook_state.json").exists())
            self.assertFalse((ws / "debug.log").exists())
            self.assertTrue((ws / "docs" / "RUNBOOK.md").is_file())

            # Default keep_memory=False cleans .btb/ while preserving docs/, Dockerfile, .env.example
            btb_sanitize.sanitize_workspace(ws, apply=True, keep_memory=False)
            self.assertFalse((ws / ".btb").exists())
            self.assertTrue((ws / "Dockerfile").is_file())
            self.assertTrue((ws / ".env.example").is_file())
            self.assertTrue((ws / "docs" / "RUNBOOK.md").is_file())
            self.assertIn("node_modules/", (ws / ".gitignore").read_text(encoding="utf-8"))

    def test_banner_svg_generation_escapes_xml(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "assets"
            out_dir.mkdir()
            banner = btb_banner.render_banner_svg(
                "A & B <Builder>", "Zero-cost & fast", "#F59E0B", "retro", "ryuki@btb"
            )
            footer = btb_banner.render_footer_svg("A & B", "Ryuki & Co", "#F59E0B", "light")
            self.assertIn("A &amp; B &lt;Builder&gt;", banner)
            self.assertIn("<animate", banner)
            self.assertNotIn("PRODUCTION READY", banner)
            self.assertIn("by Ryuki &amp; Co", footer)
            self.assertIn("<animateTransform", footer)

    def test_installer_dry_run_and_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "skills" / "bob-the-builder"
            install_skill.install_skill(dest, use_symlink=False, dry_run=False)
            self.assertTrue((dest / "SKILL.md").is_file())
            self.assertTrue((dest / "scripts" / "btb_audit.py").is_file())
            self.assertTrue((dest / "scripts" / "btb_brain.py").is_file())
            self.assertTrue((dest / "scripts" / "btb_handoff.py").is_file())
            self.assertTrue((dest / "scripts" / "btb_radar.py").is_file())
            self.assertTrue((dest / "scripts" / "btb_hook.py").is_file())

    def test_multi_agent_plugin_manifests_and_bundles(self) -> None:
        canonical = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

        json_manifests = [
            "hooks.json",
            "gemini-extension.json",
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            ".codex-plugin/plugin.json",
            ".agents/plugins/marketplace.json",
            ".cursor-plugin/plugin.json",
            ".cursor-plugin/marketplace.json",
            ".antigravity-plugin/plugin.json",
            "plugins/claude/.claude-plugin/plugin.json",
            "plugins/codex/.codex-plugin/plugin.json",
            "plugins/codex/plugin.json",
            "plugins/gemini/gemini-extension.json",
            "plugins/cursor/.cursor-plugin/plugin.json",
        ]
        for rel in json_manifests:
            path = REPO_ROOT / rel
            self.assertTrue(path.is_file(), f"Missing manifest {rel}")
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict)

        claude_mkt = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / claude_mkt["plugins"][0]["source"]).is_dir())

        codex_mkt = json.loads((REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / codex_mkt["plugins"][0]["source"]["path"]).is_dir())

        cursor_mkt = json.loads((REPO_ROOT / ".cursor-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / cursor_mkt["plugins"][0]["path"]).is_dir())

        agy_manifest = json.loads((REPO_ROOT / ".antigravity-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / agy_manifest["logo"]).is_file())

        for skill_copy in (
            REPO_ROOT / "skills" / "bob-the-builder" / "SKILL.md",
            REPO_ROOT / "plugins" / "claude" / "skills" / "bob-the-builder" / "SKILL.md",
            REPO_ROOT / "plugins" / "codex" / "skills" / "bob-the-builder" / "SKILL.md",
            REPO_ROOT / "plugins" / "gemini" / "skills" / "bob-the-builder" / "SKILL.md",
            REPO_ROOT / "plugins" / "cursor" / "skills" / "bob-the-builder" / "SKILL.md",
        ):
            self.assertTrue(skill_copy.is_file(), f"Missing {skill_copy}")
            self.assertEqual(skill_copy.read_text(encoding="utf-8"), canonical)

        self.assertTrue((REPO_ROOT / "plugins" / "claude" / "agents" / "btb-builder.md").is_file())
        self.assertTrue((REPO_ROOT / "plugins" / "codex" / "agents" / "btb-builder.toml").is_file())
        self.assertTrue((REPO_ROOT / "plugins" / "gemini" / "GEMINI.md").is_file())
        mdc = (REPO_ROOT / "plugins" / "cursor" / "rules" / "bob-the-builder.mdc").read_text(encoding="utf-8")
        self.assertIn("alwaysApply:", mdc)
        self.assertIn("globs:", mdc)
        self.assertIn("description:", mdc)


if __name__ == "__main__":
    unittest.main()
