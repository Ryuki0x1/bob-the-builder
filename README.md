<p align="center">
  <img src="./assets/banner.svg" alt="Bob-the-Builder (BTB) Animated Retro Banner" width="100%" />
</p>

<p align="center">
  <strong>Two-stage Q&amp;A, context-gated, zero-hallucination autonomous software engineering skill &amp; multi-agent plugin.</strong>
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

**Bob-the-Builder (`bob-the-builder`)** turns **Claude Code**, **OpenAI Codex**, **Gemini CLI**, **Cursor**, and **Antigravity (`agy`)** into an end-to-end engineering team with **two-stage Q&A**, **auto-created subagents**, and **context-gated phases**—activating only what each project actually needs.

## Architecture

```mermaid
flowchart LR
    subgraph Discover ["1 · Discover"]
        direction TB
        A1["Pre-Q&A"] --> A2["Live Research"] --> A3["Post-Q&A"]
    end
    subgraph Build ["2 · Architect & Build"]
        direction TB
        B1["Blueprint Lock"] --> B2["Spikes & Code"] --> B3["Cold QA"]
    end
    subgraph Polish ["3 · Harden & Polish"]
        direction TB
        C1["Infisical & Security"] --> C2["DESIGN.md & UI"] --> C3["Demo & Captures"]
    end
    subgraph Ship ["4 · Ship"]
        direction TB
        D1["Audit & Sanitize"] --> D2["GitHub Release"]
    end
    Discover --> Build --> Polish --> Ship
```

## Key Capabilities

- **Two-Stage Q&A Loop**: Interviews before research (Phase 1) and after research (Phase 3) across scope, reference fidelity (`inspired` vs. `clone_with_variations`), stack, verified `$0` free-tier services, folder tree, secrets, UI, demo, and publish mode—with **"Let BTB decide"** on every choice.
- **Subagents & Multi-CLI Orchestration**: Supports **`in_chat_subagents`**, **`swarm`**, **`cli_multi`** (`agy`, `codex`, `claude`, `gemini` via `btb_spawn.py`), or **`sequential`**. Auto-scaffolds specialist workers strictly for `active_phases` (`btb_agents.py`).
- **Context-Gated Execution**: Classifies `project_archetype` in `.btb/CONSTRAINTS.json` and skips irrelevant skills/phases automatically.
- **Anti-Hallucination & Aspect-by-Aspect QA**: Enforces `[OBS]` / `[SRC:<url>]` / `[UNVERIFIED]` tagging, `TRACEABILITY.md`, cold Phase 7 QA across every project aspect (logic, data, API, security, UI box/layout placement, build/perf, docs), and `btb_audit.py --check-evidence`.
- **ICM Stage Memory**: Scaffolds `.btb/01_intake_qna/`–`.btb/11_release/` (`RinDig/icm-architect` pattern) with isolated `CONTEXT.md` contracts.
- **Security, Impeccable UI Craft & Product Demos**: Integrates **Infisical**, `pbakaus/impeccable` layout/box placement checks & craft floor, `VoltAgent/awesome-design-md`, curated non-slop UI registries (`shadcn/ui`, `daisyUI`, `BoardUI`, `RareUI`, `Magic UI`, `Aceternity UI`, `React Bits`, `assistant-ui`, `AI Elements`, `CopilotKit`), `logo-design`, `readme-screenshots`, `product-demo-agent-toolkit`, and `readme-skill` patterns.

## Plugin & Skill Installation

| Agent / Harness | Direct GitHub Install | Manifest |
|---|---|---|
| **Claude Code** | `/plugin marketplace add Ryuki0x1/bob-the-builder` then `/plugin install bob-the-builder@ryuki0x1-bob-the-builder` | [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) & [`plugins/claude/`](./plugins/claude/README.md) |
| **OpenAI Codex** | `codex plugin marketplace add Ryuki0x1/bob-the-builder` then `codex plugin add bob-the-builder@ryuki0x1-plugins` | [`.agents/plugins/marketplace.json`](./.agents/plugins/marketplace.json) & [`.codex-plugin/plugin.json`](./.codex-plugin/plugin.json) |
| **Gemini CLI** | `gemini extensions install https://github.com/Ryuki0x1/bob-the-builder` | [`gemini-extension.json`](./gemini-extension.json) & [`plugins/gemini/`](./plugins/gemini/README.md) |
| **Cursor** | Import `https://github.com/Ryuki0x1/bob-the-builder` via Cursor Marketplace / Plugin import or [`plugins/cursor/`](./plugins/cursor/README.md) | [`.cursor-plugin/plugin.json`](./.cursor-plugin/plugin.json) & [`rules/bob-the-builder.mdc`](./rules/bob-the-builder.mdc) |
| **Antigravity (`agy`)** | Point plugin loader at repo root | [`.antigravity-plugin/plugin.json`](./.antigravity-plugin/plugin.json) & [`rules/AGENTS.md`](./rules/AGENTS.md) |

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
