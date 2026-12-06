# Phase-to-Skill Routing & Built-In Fallbacks

`btb_init.py` indexes installed skills into `.btb/SKILL_REGISTRY.json` and scaffolds ICM stage folders (`.btb/01_intake_qna/`–`.btb/11_release/`). **Never treat any external skill as mandatory**: activate only skills matching `execution_plan.selected_skills` in `.btb/CONSTRAINTS.json` (see [context-selection.md](context-selection.md)).

| Phase | Subagent Role | Context-Triggered Skills (Optional) | Built-In BTB Fallback |
|---|---|---|---|
| **1. Pre-Research Q&A** | Intake Lead | `grilling` *(light)* | [discovery-and-free-tier.md](discovery-and-free-tier.md) -> `.btb/01_intake_qna/INTAKE.md` |
| **2. Deep Research** | `btb-researcher` | `agent-reach`, `research`, `toolfolio.com` | [research-methodology.md](research-methodology.md) -> `.btb/02_research/EVIDENCE.md` |
| **3. Post-Research Q&A** | Product Lead | `grilling`, `grill-me`, `grill-with-docs`, `to-questionnaire` | [discovery-and-free-tier.md](discovery-and-free-tier.md) -> `.btb/03_blueprint_qna/BLUEPRINT_QNA.md` |
| **4. Blueprint & Critic** | `btb-critic` | `to-spec`, `to-tickets` | `btb_agents.py`, `CONSTRAINTS.json`, `04_contract_critic/TRACEABILITY.md` |
| **5. Architecture & Spikes** | `btb-architect` | `icm-architect`, `domain-modeling`, `wayfinder`, `codebase-design`, `software-factory`, `archify`, `prototype`, `cloudflare` | `.btb/05_architecture/` (`ARCHITECTURE.md`, `DECISIONS.md`, `SKILL_NOTES.md`) |
| **6. Core Engineering** | `btb-builder` | `implement`, `implement-spec`, `tdd`, `diagnosing-bugs`, `workers-best-practices`, `frameworks-on-cloudflare` | Modular build + unit tests + lint/typecheck |
| **7. Independent QA** | `btb-qa` *(cold)* | `impeccable` (`detect --scope layout`, `audit`), `code-review`, `playwright` | [qa-verification.md](qa-verification.md) -> aspect-by-aspect QA + `[OBS]` proofs |
| **8. Security & Secrets** *(Cond.)* | `btb-security` | `infisical`, `security-audit`, `security-best-practices`, `git-guardrails-claude-code` | [security-and-secrets.md](security-and-secrets.md) + `scripts/btb_audit.py` |
| **9. Design & UI/UX** *(Cond.)* | `btb-designer` | `impeccable`, `awesome-design-md`, `logo-design`, `ui-ux-pro-max`, `unslop`, `frontend-design`, `web-design-guidelines`, `web-perf`, `react-best-practices`, `technical-web-seo` | [ui-premium-craft.md](ui-premium-craft.md) + context-matched UI registries |
| **10. Captures & Demo** *(Cond.)* | `btb-demo` | `readme-screenshots`, `product-demo-agent-toolkit`, `remotion`, `archify` (story/video) | [product-demo-guide.md](product-demo-guide.md) |
| **11. Release & Publish** | `btb-publisher` | `readme-skill`, `logo-design`, `archify`, `canvas-design`, `pr` | [github-publisher.md](github-publisher.md) + `btb_banner.py`, `btb_audit.py`, `btb_sanitize.py` |
