"""Unit and validation tests for Bob-the-Builder (BTB) skill scripts."""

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
import btb_init  # noqa: E402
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

            found = btb_init.discover_skills(ws, [extra_skills])
            names = {s["name"]: s for s in found}
            self.assertIn("grilling", names)
            self.assertIn("pod_1_discovery_arch", names["grilling"]["pods"])
            self.assertIn("pod_3_ui_ux", btb_init.classify_pods("impeccable", "Frontend layout craft audit"))

            btb_dir = btb_init.scaffold_btb_dir(ws, "DemoApp", found)
            self.assertTrue((btb_dir / "CONSTRAINTS.json").is_file())
            self.assertTrue((btb_dir / "CONTEXT.md").is_file())
            self.assertTrue((btb_dir / "01_intake_qna" / "CONTEXT.md").is_file())
            self.assertTrue((btb_dir / "02_research" / "EVIDENCE.md").is_file())
            self.assertTrue((btb_dir / "04_contract_critic" / "TRACEABILITY.md").is_file())
            self.assertTrue((btb_dir / "05_architecture" / "DECISIONS.md").is_file())
            self.assertTrue((btb_dir / "11_release" / "CONTEXT.md").is_file())
            self.assertTrue((btb_dir / "SKILL_REGISTRY.json").is_file())

    def test_audit_catches_secrets_and_banned_tools(self) -> None:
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

            bad_report = btb_audit.run_audit(ws, pre_publish=False, strict_clean=False)
            self.assertFalse(bad_report["passed"])
            joined = "\n".join(bad_report["errors"])
            self.assertIn("Banned tool 'firebase'", joined)
            self.assertIn("GitHub Token", joined)
            self.assertIn("Infisical Service Token", joined)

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
            # Phase 9 was not active, so designer must not be created
            self.assertFalse((ws / ".agents" / "agents" / "btb-designer.md").exists())
            self.assertEqual(len(created), 9)

            # User-owned agent must survive sanitize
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

    def test_sanitize_preserves_project_files_and_cleans_scratch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "package.json").write_text('{"name":"app"}', encoding="utf-8")
            (ws / "Dockerfile").write_text("FROM node:22\n", encoding="utf-8")
            (ws / ".env.example").write_text("API_KEY=\n", encoding="utf-8")
            (ws / ".btb").mkdir()
            (ws / ".btb" / "CONSTRAINTS.json").write_text("{}", encoding="utf-8")
            (ws / "debug.log").write_text("trace\n", encoding="utf-8")

            dry = btb_sanitize.sanitize_workspace(ws, apply=False)
            self.assertIn("node", dry["detected_stacks"])
            self.assertIn(".btb", dry["remove_dirs"])
            self.assertIn("debug.log", dry["remove_files"])
            self.assertTrue((ws / ".btb").exists())

            btb_sanitize.sanitize_workspace(ws, apply=True)
            self.assertFalse((ws / ".btb").exists())
            self.assertFalse((ws / "debug.log").exists())
            self.assertTrue((ws / "Dockerfile").is_file())
            self.assertTrue((ws / ".env.example").is_file())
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

    def test_multi_agent_plugin_manifests_and_bundles(self) -> None:
        canonical = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

        json_manifests = [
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

        # Verify relative paths inside marketplaces and bundles resolve cleanly
        claude_mkt = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / claude_mkt["plugins"][0]["source"]).is_dir())

        codex_mkt = json.loads((REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / codex_mkt["plugins"][0]["source"]["path"]).is_dir())

        cursor_mkt = json.loads((REPO_ROOT / ".cursor-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / cursor_mkt["plugins"][0]["path"]).is_dir())

        agy_manifest = json.loads((REPO_ROOT / ".antigravity-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / agy_manifest["logo"]).is_file())

        # Verify standalone bundles keep SKILL.md synchronized and include native extras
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
