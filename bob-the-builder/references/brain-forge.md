# Runtime Brain Forge & Self-Improving Skill Authoring (Tier 3)

Never create bloated static skill packs for every SaaS tool on Earth, and never generate ungrounded skills from scratch without domain floors. Use the **3-Tier Hybrid Brain Forge**:

## 1. Tiered Brain Composition
1. **Tier 1 (Universal Spine)**: `bob-the-builder/SKILL.md` + `rules/AGENTS.md` standing invariants (Two-Stage Q&A, `[OBS]`/`[SRC]` evidence, Infisical security floor, employee handoff docs, session continuity).
2. **Tier 2 (5 Curated Sector Blueprints)**: Thin on-demand playbooks in `references/brains/` (`automation-webhook`, `web-ui`, `soft-eng-api`, `devops-security`, `research-eval`).
3. **Tier 3 (Dynamic Project/Product Brain)**: Synthesized per project/stack at Phase 4 (or on domain pivot) via `scripts/btb_brain.py forge`.

## 2. Forging a Brain Mid-Session
1. **Run Skill & MCP Radar First**:
   ```bash
   python <skill_dir>/scripts/btb_radar.py --workspace . --archetype <archetype> --search-remote "<domain or tool>"
   ```
   Check local installed skills, Antigravity Marketplace (`search_marketplace`), connected MCPs, and vetted `skills.sh` packages (prefer official orgs or `>= 1,000` installs; audit before trusting scripts). **Proactively propose missing high-impact skills/MCPs as default-selected choices in Phase 3 Q&A** so approved tools are installed and active before Phase 5/6 execution.
2. **Synthesize Active `BRAIN.md` (Immediate Same-Turn Use)**:
   ```bash
   python <skill_dir>/scripts/btb_brain.py forge --workspace . --project <slug> --brain <sector1> --brain <sector2> --focus "<product specifics>"
   ```
   Read `.btb/projects/<slug>/BRAIN.md` immediately so newly synthesized rules apply **in the current turn** without waiting for harness skill refresh.
3. **Promote Reusable Brains (`--promote`) When Warranted**:
   When a combination (e.g., `n8n + Shopify + Infisical`) will be reused across sessions or teammates, pass `--promote` to generate:
   - `.agents/skills/brain-<slug>/SKILL.md` + `references/domain-blueprint.md`
   - `.agents/skills/brain-<slug>/evals/evals.json` (behavioral regression tests, `skill-creator` / `writing-skills` TDD pattern)
   - `.agents/agents/brain-<slug>.md` (specialist subagent profile)

## 3. Quality Gate for Generated Skills
Always run `python <skill_dir>/scripts/btb_brain.py validate <path/to/SKILL.md>` before finalizing:
- Lowercase hyphenated `name`, third-person trigger-rich `description` (`<= 1024` chars).
- Body `< 500` lines (`<= 250` preferred) with bulky details in `references/`.
- Explicit verification gate and zero hardcoded credentials.
- After real runs uncover new API quirks or user preferences, log via `btb_handoff.py log-lesson` and update the promoted `domain-blueprint.md` + `evals.json`.
