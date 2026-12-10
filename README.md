<p align="center">
  <img src="./assets/banner.svg" alt="Bob-the-Builder (BTB) Animated Retro Banner" width="100%" />
</p>

<p align="center">
  <strong>Multi-project, context-optimized autonomous engineering &amp; Brain Forge orchestrator (v5.0.0) for senior-level shipping across Claude Code, Codex, Gemini CLI, Cursor, and Antigravity.</strong>
</p>

<p align="center">
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue.svg?style=flat-square" alt="License: Apache-2.0" /></a>
  <a href="./plugins/claude/README.md"><img src="https://img.shields.io/badge/Claude_Code-Plugin-F97316?style=flat-square" alt="Claude Code Plugin" /></a>
  <a href="./plugins/codex/README.md"><img src="https://img.shields.io/badge/OpenAI_Codex-Plugin-111827?style=flat-square" alt="OpenAI Codex Plugin" /></a>
  <a href="./plugins/gemini/README.md"><img src="https://img.shields.io/badge/Gemini_CLI-Extension-3B82F6?style=flat-square" alt="Gemini CLI Extension" /></a>
  <a href="./plugins/cursor/README.md"><img src="https://img.shields.io/badge/Cursor-Plugin-8B5CF6?style=flat-square" alt="Cursor Plugin" /></a>
  <a href="./.antigravity-plugin/plugin.json"><img src="https://img.shields.io/badge/Antigravity-Plugin-F59E0B?style=flat-square" alt="Antigravity Plugin" /></a>
  <a href="#standalone-skill-install"><img src="https://img.shields.io/badge/skills.sh-npx_skills_add-10B981?style=flat-square" alt="npx skills add" /></a>
</p>

---

**Bob-the-Builder (`bob-the-builder` v5)** turns **Antigravity (`agy`)**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, and **Cursor** into an adaptive, production-hardened engineering team with **3-Tier Expert Brains**, **Multi-Project Isolation**, **Skill & MCP Radar**, **Infisical + Webhook Security**, and **Zero-Context-Loss Session Handoffs**.

## Architecture

```mermaid
flowchart LR
    subgraph Route ["1 · Route & Discover"]
        direction TB
        A1["Multi-Project Index"] --> A2["2-Stage Q&A + Accounts"] --> A3["Skill, MCP & Live Research"]
    end
    subgraph Forge ["2 · Brain Forge & Build"]
        direction TB
        B1["5 Sector Blueprints"] --> B2["Forge Project BRAIN.md"] --> B3["Spikes & Modular Code"]
    end
    subgraph Harden ["3 · Verify & Craft"]
        direction TB
        C1["Cold QA + [OBS]"] --> C2["Infisical & HMAC Audit"] --> C3["impeccable + taste-skill"]
    end
    subgraph Ship ["4 · Handoff & Ship"]
        direction TB
        D1["Employee docs/ Pack"] --> D2["HANDOFF.md + Retro Fold"] --> D3["Sanitize & Publish"]
    end
    Route --> Forge --> Harden --> Ship
```

## Key Capabilities (v5.0.0)

- **3-Tier Adaptive Brains (`btb_brain.py`)**: Ships **5 thin on-demand Sector Blueprints** (`automation-webhook`, `web-ui`, `soft-eng-api`, `devops-security`, `research-eval`) inside `references/brains/` (`0` context overhead until activated) plus a runtime **Brain Forge** that synthesizes project-active `BRAIN.md` contracts and optional promoted `.agents/skills/brain-*/SKILL.md` + `evals.json`.
- **Multi-Project Same-Chat Routing (`btb_init.py --project`)**: Manages multiple linked projects inside `.btb/ACTIVE_PROJECTS.json` and `.btb/projects/<slug>/` so switching between an `n8n` webhook pipeline and a SaaS web app never leaks or overwrites context.
- **Skill, MCP & Account Radar (`btb_radar.py`)**: Inventories local skills, MCP configs (`mcp_config.json`), and CLI readiness; pairs with Marketplace (`search_marketplace`) and trust-vetted `skills.sh` searches (`npx skills find`), plus mandatory deployment/account/MCP discovery for automations (`n8n`, `Make.com`, `@infisical/mcp`).
- **Self-Improving Session Continuity & Native Antigravity Hooks (`btb_handoff.py`, `btb_hook.py`, `hooks.json`)**:
  - Secret-redacted `< 2 KB` `HANDOFF.md` + `STATE.json` checkpoints prevent context rot across long chats and compactions.
  - `LESSONS.jsonl` -> `FACTS.json` folds confirmed operational quirks (`>= 2` verified hits) while pruning contradicted facts.
  - Antigravity `SessionStart` + `PostToolUse`/`PreInvocation` hooks inject active handoff memory and break 3-strike identical failure loops deterministically without extra judge LLM overhead.
- **Production Security & Capable-Employee Handoff (`btb_audit.py`)**: Enforces Infisical-first secrets, raw-body webhook HMAC + timestamp replay + idempotency checks (`--check-automation`), and verifies the committed **Employee Handoff Pack** (`docs/ARCHITECTURE.md`, `docs/CONFIGURATION.md`, `docs/RUNBOOK.md`, `docs/SECURITY.md`, `.env.example`) via `--check-handoff`.
- **Design Craft & Anti-Slop UI**: Integrates `impeccable`, `taste-skill` (`design-taste-frontend`), `DESIGN.md`, curated UI registries (`shadcn/ui`, `daisyUI`, `BoardUI`, `RareUI`, `Magic UI`, `Aceternity UI`, `React Bits`, `assistant-ui`, `AI Elements`, `CopilotKit`), and 4-breakpoint visual/DOM box audits.

## Plugin & Skill Installation

| Agent / Harness | Direct GitHub Install | Manifest |
|---|---|---|
| **Antigravity (`agy`)** | Point plugin loader at repo root | [`.antigravity-plugin/plugin.json`](./.antigravity-plugin/plugin.json), [`hooks.json`](./hooks.json) & [`rules/AGENTS.md`](./rules/AGENTS.md) |
| **Claude Code** | `/plugin marketplace add Ryuki0x1/bob-the-builder` then `/plugin install bob-the-builder@ryuki0x1-bob-the-builder` | [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) & [`plugins/claude/`](./plugins/claude/README.md) |
| **OpenAI Codex** | `codex plugin marketplace add Ryuki0x1/bob-the-builder` then `codex plugin add bob-the-builder@ryuki0x1-plugins` | [`.agents/plugins/marketplace.json`](./.agents/plugins/marketplace.json) & [`.codex-plugin/plugin.json`](./.codex-plugin/plugin.json) |
| **Gemini CLI** | `gemini extensions install https://github.com/Ryuki0x1/bob-the-builder` | [`gemini-extension.json`](./gemini-extension.json) & [`plugins/gemini/`](./plugins/gemini/README.md) |
| **Cursor** | Import `https://github.com/Ryuki0x1/bob-the-builder` via Cursor Marketplace / Plugin import or [`plugins/cursor/`](./plugins/cursor/README.md) | [`.cursor-plugin/plugin.json`](./.cursor-plugin/plugin.json) & [`rules/bob-the-builder.mdc`](./rules/bob-the-builder.mdc) |

### Standalone Skill Install

```bash
# Universal skills.sh CLI
npx skills add Ryuki0x1/bob-the-builder

# Or local cross-harness installer
python scripts/install_skill.py --target antigravity-workspace --workspace /path/to/project
python scripts/install_skill.py --target codex
python scripts/install_skill.py --target claude
python scripts/install_skill.py --target cursor
python scripts/install_skill.py --target agents
```

## Verification

```bash
python -B scripts/build_plugins.py
python -B -m unittest discover -s tests -v
```

<p align="center">
  <a href="https://github.com/Ryuki0x1">
    <img src="./assets/footer.svg" alt="Bob-the-Builder — Made with heart by Ryuki" width="100%" />
  </a>
</p>
