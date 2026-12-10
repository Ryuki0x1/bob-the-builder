# Context-Driven Activation & Skill Selection Matrix

Never load every phase or force every skill onto a project. In **Phase 4** (after Pre-Research Q&A, Deep Research, and Post-Research Q&A), classify the project's `archetype` and activate **only** the phases, Tier-2 brains, external skills, and subagent workers that fit. Record choices in `CONSTRAINTS.json -> execution_plan` (`active_phases`, `active_brains`, `selected_skills`, `skipped`).

## 1. Project Archetype Activation Matrix

| Project Archetype | Always Active Phases | Conditional Phases | Default Tier-2 Brains | Typical Context-Matched Skills | Usually Skipped |
|---|---|---|---|---|---|
| **Automation & Integrations** (`automation_and_integrations`) | `0, 1, 2, 3, 4, 5, 6, 7, 8, 11` | `9` (only if admin/trigger UI exists), `10` | `automation-webhook`, `devops-security`, `research-eval` | `n8n-skills`, `n8n-io/skills`, `integromat/make-skills`, `@infisical/mcp`, `trailofbits` | Frontend animation kits |
| **CLI / Local Script / Library** | `0, 1, 2, 3, 4, 5, 6, 7, 11` | `8` (if API keys/auth exist), `10` | `soft-eng-api`, `research-eval` | `tdd`, `code-review`, `readme-skill`, `archify` | `awesome-design-md`, `impeccable`, `taste-skill`, UI registries |
| **Backend API / Pipeline / Worker** | `0, 1, 2, 3, 4, 5, 6, 7, 8, 11` | `10` | `soft-eng-api`, `devops-security`, `research-eval` | `agent-reach`, `domain-modeling`, `tdd`, `infisical`, `security-audit`, `cloudflare` | UI registries, `taste-skill`, `impeccable` |
| **Web App / SaaS / Dashboard** | `0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11` | `10` | `web-ui`, `soft-eng-api`, `devops-security`, `research-eval` | `impeccable`, `design-taste-frontend`, `awesome-design-md`, `shadcn/ui`, `infisical`, `readme-screenshots` | `mcpfs` (unless Linux) |
| **AI Agent / Chat / Copilot App** | `0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11` | `10` | `soft-eng-api`, `web-ui`, `devops-security`, `research-eval` | `assistant-ui` / `AI Elements` / `CopilotKit`, `infisical`, `icm-architect`, `impeccable` | Marketing hero kits if internal |
| **Landing Page / Static Showcase** | `0, 1, 2, 3, 4, 5, 6, 7, 9, 11` | `8` (skip if zero keys/forms), `10` | `web-ui`, `research-eval` | `impeccable`, `design-taste-frontend`, `awesome-design-md`, `RareUI`/`Magic UI`, `logo-design`, `web-perf` | Heavy backend DB/workers |
| **Agent Workspace / ICM / Knowledge** | `0, 1, 2, 3, 4, 5, 6, 7, 11` | `8` (if keys exist), `10` | `soft-eng-api`, `research-eval` | `icm-architect`, `skill-creator`, `handoff`, `domain-modeling`, `archify` | Frontend UI registries |

## 2. Per-Skill Activation Triggers (Zero Mandatory Bloat)

| Skill / Tool | Activate ONLY When... | Skip When... |
|---|---|---|
| `btb_radar.py` / `find-skills` | Discovering missing domain skills, Marketplace plugins, or MCP configs | Pure offline/trivial task with tools already loaded |
| `n8n-skills` / `make-mcp-reference` | Building or debugging `n8n` or `Make.com` scenarios/workflows | Non-automation apps |
| `infisical` / `@infisical/mcp` | Project handles API keys, webhook HMAC secrets, OAuth, DB URLs, or multi-env deploys | Zero-secret static site or offline CLI |
| `impeccable` + `taste-skill` | Project renders HTML/CSS/React/mobile UI | Pure headless CLI, backend API, or headless workflow |
| `handoff` / `btb_handoff.py` | At every completed phase, before `/compact`, or switching projects in a multi-project chat | Single-turn trivial lookup |
| `TokenEconomizer` *(CLI companion)* | Running `cli_multi` with `codex` or `claude` workers on multi-session builds | Native Antigravity (`agy`) turns (use `btb_hook.py` instead) |

## 3. Anti-Hallucination & Evidence Protocol
1. **Claim Tagging**: `[OBS]` (observed file/tool output), `[SRC:<url>]` (live official docs in `EVIDENCE.md`), `[UNVERIFIED]` (must resolve before Phase 6 or 11).
2. **Traceability Matrix**: Keep `04_contract_critic/TRACEABILITY.md` rows `PENDING` until Phase 7/11 fills `[OBS]` proof.
3. **Cold Verification Separation**: Phase 7 QA and Phase 8 Security run after final Phase 6/9 edits.
4. **Honest Stop on Missing Toolchains**: Report exact gaps (`gh`, `infisical`, `playwright`, MCP auth) instead of faking execution.
