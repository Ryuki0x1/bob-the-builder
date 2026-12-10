# Two-Stage Guided Q&A & Connectivity Playbook (Phases 1 & 3)

Never guess vague intent, silent account choices, or deployment targets. Run **two structured question-wise Q&A stages**—one *before* research and one *after* research—offering plain-English defaults and **"Let BTB decide (using your best verified recommendation)"** on every choice.

---

## Stage A: Pre-Research Intake Q&A (Phase 1 — Before Research)

Ask 1 concise round before launching deep Phase 2 research:

1. **Project Scope & Multi-Project Mode**: Is this a single project or part of a multi-project workspace in this chat (e.g., an n8n automation + a SaaS web app)? Give project slug(s) if multi-project.
2. **Goal & Audience**: What problem should this solve and who operates/uses it? *(Or: "Suggest the strongest angle from my short prompt.")*
3. **References / Inspiration**: Any websites, apps, workflows, or repos to model after? *(Ask immediately: **Inspired** vs. **Closest clone with targeted variations**.)*
4. **Accounts, Connectivity & Secrets**: Which existing platforms/accounts should this connect to (`GitHub`, `n8n`, `Make`, `Infisical`, `Cloudflare`, etc.), or should BTB check/propose options first? *(Defaults to **Infisical** when secrets exist.)*
5. **Budget Boundary**: `$0 Free-Tier Only`, `Capped ($X/mo)`, `Flexible`, or **Let BTB decide** *(defaults to `$0` free-tier first)*.
6. **Control Level & Orchestration Mode**:
   - *Control*: `Beginner / Guided`, `Hands-On`, or **Let BTB decide**.
   - *Orchestration*: `In-Chat Subagents / Swarm`, `Multi-Instance CLI` (`agy`/`codex`/`claude`/`gemini`), `Sequential`, or **Let BTB decide**.

Save answers to `01_intake_qna/INTAKE.md`. Then execute **Phase 2 (Deep Research & Skill/MCP Radar)** logging primary URLs + dates in `02_research/EVIDENCE.md`.

---

## Stage B: Post-Research Full Project Blueprint Q&A (Phase 3 — After Research)

Share a concise summary of Phase 2 findings (competitors, 1–2 star pain points, Skill/MCP radar results, live free-tier limits), then confirm every architectural knob question-wise (with **"Let BTB decide"** on each):

1. **Features & v1 Scope**: Propose 3–5 researched v1 features vs. v2 deferrals.
2. **Reference Fidelity Re-Check** *(mandatory for every reference)*: *(a) Inspired* vs. *(b) Closest clone with targeted variations* (record `requested_variations`).
3. **Workflow, Connectivity, Accounts & MCP Matrix** *(mandatory for automations/integrations/APIs)*:
   - Workflow topology (triggers, error paths, DLQ/retry SLA, idempotency store).
   - **Where to deploy** (live limits compared: n8n Cloud vs. self-hosted Docker/Railway/Fly/Render vs. Make.com vs. Cloudflare Workers).
   - **Which accounts & environments** (`dev`/`staging`/`prod`, personal vs. work orgs, OAuth apps).
   - **MCP Servers & Proactive Companion Skills *(Default-Selected in Planning)***: Never defer high-impact companion skills as passive post-build suggestions. Present every vetted missing skill/MCP from Phase 2 (`btb_radar.py` + `search_marketplace`, e.g., `leonxlnx/taste-skill@design-taste-frontend`, `n8n-io/skills`, `integromat/make-skills@make-mcp-reference`, `@infisical/mcp`, `trailofbits/skills@insecure-defaults`) **as a recommended default** right here in Phase 3 Q&A (`Install & activate for this build (Recommended)` vs. `Skip` vs. `Let BTB decide`). Install/wire approved `skills.sh` packages (`npx skills add <pkg> -y`) or surface Marketplace `<plugin-card>` links **before** Phase 5 architecture/coding starts.
4. **Tech Stack**: Language, frameworks, package manager, testing/linting tools *(or Let BTB decide)*.
5. **Infrastructure & Free-Tier Matrix**: Present only needed slots with **live-verified** limits from `EVIDENCE.md`:

| Slot | Limits Verified Live | Proven Zero-Cost Candidates |
|---|---|---|
| Static / Frontend | Bandwidth, commercial rules, build mins | GitHub Pages, Cloudflare Pages, Vercel Hobby, Netlify Starter |
| Compute / Automation | Request/execution caps, timeout, cold starts | Cloudflare Workers, self-hosted Docker/Fly/Render, GitHub Actions, n8n/Make free |
| Database / Idempotency | Storage/row caps, pause rules, TTL | Local SQLite, Cloudflare D1/KV, Supabase Free, Neon Free, Turso, Upstash Redis |
| Secrets Manager | Identity/env caps, self-host option | Infisical Cloud Free (5 identities / 3 envs) or self-hosted, platform secrets |
| Storage / Auth / AI | GB, MAUs, RPM/RPD | Cloudflare R2, Clerk/Auth.js, Resend free, Ollama / BYOK |

6. **Project Folder Structure & Employee Handoff**: Confirm proposed directory tree, config isolation, and whether to generate the **Employee Handoff Pack** (`docs/ARCHITECTURE.md`, `CONFIGURATION.md`, `RUNBOOK.md`, `SECURITY.md`, `.env.example`) — *(recommended: Yes)*.
7. **Security & Secrets**: `Infisical` (`infisical run` / `@infisical/mcp`), platform native secrets, gitignored `.env` + `.env.example`, plus webhook HMAC + replay window (`300s`) + idempotency.
8. **UI/UX & Brand Direction** *(skip if headless)*: `PRODUCT.md` + `DESIGN.md`, `impeccable` + `taste-skill`, non-slop registries, `logo-design`, or *Let BTB decide*.
9. **Product Demo & Real Screenshots**: Walkthrough video, real screenshots, both, none, or *Let BTB decide*.
10. **GitHub & Publishing**: `confirm` *(default)*, `auto`, `local_only`, visibility, license, or *Let BTB decide*.

Save to `03_blueprint_qna/BLUEPRINT_QNA.md`. In **Phase 4**, lock `CONSTRAINTS.json`, forge `BRAIN.md` (`btb_brain.py forge`), generate `TRACEABILITY.md`, scaffold active subagents, pass cold Critic, and run `btb_handoff.py checkpoint`.
