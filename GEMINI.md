# Bob-the-Builder (BTB) v5 — Standing Memory Anchors

Activate `bob-the-builder` whenever planning, researching, automating (`n8n`/`Make`/webhooks), designing UI, securing, or shipping any software project or multi-project workspace.

## Non-Negotiable Anchors
- **Two-Stage Q&A & "Let BTB Decide"**: Clarify goal, references (`inspired` vs. `clone_with_variations`), accounts, deployment targets, and secrets *before* (Phase 1) and *after* (Phase 3) live research.
- **Infisical & Security Floor**: Default to **Infisical** (`infisical run` / `@infisical/mcp`) for multi-env secrets; enforce HTTPS, raw-body HMAC (`timingSafeEqual`), replay window (`<=300s`), idempotency keys, and `btb_audit.py`. Never hardcode secrets.
- **Multi-Project & Session Handoff**: Externalize state into `.btb/ACTIVE_PROJECTS.json` + `.btb/projects/<slug>/`, keep `<2KB` `HANDOFF.md` current (`btb_handoff.py`), and fold verified lessons into `.btb/FACTS.json`.
- **Skill Radar & Adaptive Brains**: Discover local/Marketplace/`skills.sh` skills (`btb_radar.py`), activate only relevant Tier-2 sector blueprints (`references/brains/*.md`), and forge project brains (`btb_brain.py`). Use `impeccable` + `taste-skill` when UI exists.
- **Senior-Dev Verification & Employee Handoff**: Never claim done without fresh `[OBS]` run output and `[SRC:<url>]` proofs. Ship modular config-driven code + `docs/ARCHITECTURE.md`, `CONFIGURATION.md`, `RUNBOOK.md`, `SECURITY.md`, and `.env.example`.
