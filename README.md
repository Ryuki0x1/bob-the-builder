<p align="center">
  <img src="./assets/banner.svg" alt="Bob-the-Builder (BTB) Banner" width="100%" />
</p>

<h1 align="center">Bob-the-Builder (BTB)</h1>

<p align="center">
  <strong>Two-stage Q&amp;A, context-driven, zero-hallucination autonomous software company skill (Phases 0–11).</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/License-Apache--2.0-blue.svg" alt="License: Apache-2.0" />
  <img src="https://img.shields.io/badge/Standard-Universal_SKILL.md-amber.svg" alt="Universal SKILL.md" />
  <img src="https://img.shields.io/badge/Python-3.8%2B_Stdlib-green.svg" alt="Python 3.8+ Stdlib" />
</p>

---

**Bob-the-Builder (`bob-the-builder`)** turns any AI coding harness—Antigravity (`agy`), Codex, Claude Code, Cursor, or Gemini CLI—into an end-to-end engineering team with **two-stage Q&A**, **auto-created phase subagents**, and **context-gated Phases 0–11**. Every decision offers clear user customization **plus** a *"Let BTB decide"* option, and **no skill or optional phase is forced** unless the project context calls for it.

## Key Capabilities

- **Two-Stage Q&A Loop (Before & After Research)**: Interviews the user in Phase 1 (goal, references, budget, control level, orchestration mode) and again in Phase 3 after deep research (features, reference fidelity `inspired` vs. `clone_with_variations`, stack, verified free-tier services, folder tree, security/secrets, UI/UX, demo, publish mode)—with *"Let BTB decide"* on every question.
- **Flexible Subagent Orchestration & Auto-Scaffolding**: User chooses **`in_chat_subagents`**, **`swarm`**, **`cli_multi`** (parallel headless `agy`, `codex`, `claude`, or `gemini` instances via `btb_spawn.py`), or **`sequential`**. `btb_agents.py` auto-scaffolds specialist role definitions (`.agents/agents/`, `.codex/agents/`, `.claude/agents/`) strictly for `active_phases`.
- **Context-Gated Execution (Zero Bloat)**: Classifies `project_archetype` in `.btb/CONSTRAINTS.json` and runs only warranted phases/skills.
- **Anti-Hallucination Evidence Protocol**: Enforces `[OBS]` / `[SRC:<url>]` / `[UNVERIFIED]` tagging, `.btb/04_contract_critic/TRACEABILITY.md`, cold Phase 7 QA separated from Phase 6 engineering, and `btb_audit.py --check-evidence`.
- **ICM-Scoped Stage Memory**: Scaffolds `.btb/01_intake_qna/` through `.btb/11_release/` (`RinDig/icm-architect` pattern) with isolated `CONTEXT.md` contracts.
- **Conditional Security, Anti-Slop UI & Product Demo**: Activates **Infisical** + OWASP checks (Phase 8), `DESIGN.md` (`VoltAgent/awesome-design-md`) + curated non-slop UI registries + `logo-design` (Phase 9), and `readme-screenshots` + `product-demo-agent-toolkit` / Remotion / `archify` (Phase 10) only when applicable.
- **Repo-Aware Docs & Safe Optional Auto-Publish**: Scans manifests/CI/tests (`Sheshiyer/readme-skill` pattern), generates SVG banners/Mermaid diagrams, defaults to dry-run `confirm`, or supports verified `auto` publishing that aborts on any audit or evidence failure.

## Architecture

```mermaid
flowchart TD
    U["User Prompt"] --> P0["Phase 0: btb_init.py -> .btb/01..11 ICM Folders + Skill Index"]
    P0 --> P1["Phase 1: Pre-Research Q&A (Goal, Refs, Budget, Orchestration Mode)"]
    P1 --> P2["Phase 2: Deep Research (agent-reach, Toolfolio, Live Free Tiers)"]
    P2 --> P3["Phase 3: Post-Research Full Q&A (Stack, Software, Tree, UI, Demo, Publish)"]
    P3 --> P4["Phase 4: Lock CONSTRAINTS.json + Auto-Create Subagents + Critic Gate"]
    P4 --> P5["Phase 5: Architecture, ICM Layout, Spikes & Upskilling"]
    P5 --> P6["Phase 6: Core Engineering & Incremental Build"]
    P6 --> P7["Phase 7: Independent Cold QA -> [OBS] Traceability Proof"]
    P7 --> P8["Phase 8 (Cond.): Security & Secrets (Infisical + btb_audit.py)"]
    P8 --> P9["Phase 9 (Cond.): DESIGN.md, Logo & Anti-Slop UI/UX"]
    P9 --> P10["Phase 10 (Cond.): Real Screenshots & Product Demo"]
    P10 --> P11["Phase 11: Repo-Aware README, SVG Banners, Sanitize & Publish"]
```

## Quickstart & Cross-Harness Install

```bash
# Antigravity (workspace .agents/skills)
python scripts/install_skill.py --target antigravity-workspace --workspace /path/to/project

# Codex (~/.codex/skills)
python scripts/install_skill.py --target codex

# Claude Code (~/.claude/skills)
python scripts/install_skill.py --target claude

# Universal ~/.agents/skills or Cursor (~/.cursor/skills)
python scripts/install_skill.py --target agents
python scripts/install_skill.py --target cursor
```

## Verification

```bash
python -B -m unittest discover -s tests -v
```

<p align="center">
  <img src="./assets/footer.svg" alt="Bob-the-Builder Footer" width="100%" />
</p>
