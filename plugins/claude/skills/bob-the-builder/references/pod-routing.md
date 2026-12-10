# Phase-to-Skill & Brain Routing (v5)

`btb_init.py` indexes installed skills into `.btb/SKILL_REGISTRY.json` (and supports multi-project isolation via `.btb/ACTIVE_PROJECTS.json` + `.btb/projects/<slug>/`). `btb_radar.py` expands discovery to MCP configs, Antigravity Marketplace, and `skills.sh`. **Never treat any external skill as mandatory**: activate only what matches `execution_plan` in `CONSTRAINTS.json`.

| Phase | Subagent Role | Tier-2 Brains / Context-Triggered Skills | Built-In BTB Script / Reference |
|---|---|---|---|
| **0. Bootstrap & Radar** | Lead | `find-skills`, `btb_radar.py` | `btb_init.py`, `btb_radar.py` -> `ACTIVE_PROJECTS.json`, `SKILL_REGISTRY.json` |
| **1. Pre-Research Q&A** | Intake Lead | `grilling` *(light)* | [discovery-and-free-tier.md](discovery-and-free-tier.md) -> `01_intake_qna/INTAKE.md` |
| **2. Deep Research** | `btb-researcher` | `research-eval`, `agent-reach`, `toolfolio.com` | [research-methodology.md](research-methodology.md) -> `02_research/EVIDENCE.md` |
| **3. Post-Research Q&A** | Product Lead | `grilling`, `grill-me`, `to-questionnaire` | [discovery-and-free-tier.md](discovery-and-free-tier.md) -> `03_blueprint_qna/BLUEPRINT_QNA.md` |
| **4. Blueprint, Brain & Critic** | `btb-critic` | `skill-creator`, `to-spec`, `to-tickets` | `btb_brain.py forge`, `btb_agents.py`, `btb_handoff.py checkpoint` |
| **5. Architecture & Spikes** | `btb-architect` | `soft-eng-api`, `automation-webhook`, `icm-architect`, `domain-modeling`, `archify` | `05_architecture/` (`ARCHITECTURE.md`, `DECISIONS.md`, `SKILL_NOTES.md`) |
| **6. Core Engineering** | `btb-builder` | `n8n-skills`, `make-mcp-reference`, `tdd`, `implement-spec`, `workers-best-practices` | Modular code, workflow JSONs, `.env.example`, unit/integration tests |
| **7. Independent QA** | `btb-qa` *(cold)* | `impeccable` (`detect --scope layout`), `taste-skill` (`gate.mjs`), `code-review`, `playwright` | [qa-verification.md](qa-verification.md) -> `[OBS]` proofs in `TRACEABILITY.md` |
| **8. Security & Secrets** *(Cond.)* | `btb-security` | `devops-security`, `infisical`, `@infisical/mcp`, `trailofbits/insecure-defaults` | [security-and-secrets.md](security-and-secrets.md) + `btb_audit.py --check-automation` |
| **9. Design & UI/UX** *(Cond.)* | `btb-designer` | `web-ui`, `impeccable`, `design-taste-frontend`, `awesome-design-md`, `logo-design` | [ui-premium-craft.md](ui-premium-craft.md) + two-pass visual/DOM QA |
| **10. Captures & Demo** *(Cond.)* | `btb-demo` | `readme-screenshots`, `ui-demo`, `webreel`, `product-demo-agent-toolkit`, `remotion` | [product-demo-guide.md](product-demo-guide.md) |
| **11. Handoff & Publish** | `btb-publisher` | `handoff`, `readme-skill`, `logo-design`, `archify` | [github-publisher.md](github-publisher.md) + `docs/`, `btb_audit.py`, `btb_handoff.py fold` |
