# Two-Stage Guided Q&A & Free-Tier Playbook (Phases 1 & 3)

Never guess vague intent or overwhelm beginners with jargon. Run **two structured Q&A stages**—one *before* research and one *after* research—and give the user an explicit **"Let BTB decide (using your best verified recommendation)"** option on every single question.

---

## Stage A: Pre-Research Intake Q&A (Phase 1 — Before Research)

Ask 1 concise round before launching deep Phase 2 research so research targets the right product, constraints, and workflow:

1. **Goal & Audience**: What problem should this solve and who is it for? *(Or choose: "Suggest the strongest product angle from my short prompt.")*
2. **References / Inspiration**: Any websites, apps, repos, or screenshots to model after? *(If provided now, immediately ask: **Inspired** vs. **Closest clone with targeted variations**.)*
3. **Budget Boundary**: `$0 Free-Tier Only`, `Capped ($X/mo)`, `Flexible`, or **Let BTB decide** *(defaults to `$0` free-tier first)*.
4. **Control Level**:
   - *Beginner / Guided*: plain-English explanations + safe recommended defaults at each step.
   - *Hands-On*: review and customize every stack/UI/folder decision.
   - *Let BTB decide*: research, pick the optimal verified setup, and confirm the full blueprint in one shot.
5. **Orchestration & Subagents Mode**:
   - *In-Chat Native Subagents / Swarm* (Antigravity `invoke_subagent`/`/swarm`, Codex subagents, Claude `Agent` tool)
   - *Multi-Instance CLI Workers* (`agy`, `codex`, `claude`, or `gemini` headless instances via `btb_spawn.py`)
   - *Single-Agent Sequential* (leanest quota/no subagents)
   - *Let BTB decide* (picks best mode supported by the active harness)

Save answers to `.btb/01_intake_qna/INTAKE.md`. Then execute **Phase 2 (Deep Research)** logging primary URLs + dates in `.btb/02_research/EVIDENCE.md`.

---

## Stage B: Post-Research Full Project Blueprint Q&A (Phase 3 — After Research)

Share a brief plain-English summary of Phase 2 findings (competitor gaps, 1–2 star pain points, live free-tier limits), then walk through every aspect of **what** and **how** the project will be built. Keep every question crisp with a recommended default and **"Let BTB decide"**:

1. **Features & v1 Scope**: Propose 3–5 researched v1 features vs. v2 deferrals.
2. **Reference Fidelity Re-Check** *(mandatory for every reference)*:
   - *(a) Inspired interpretation* — fresh visual identity, layout, and copy, OR
   - *(b) Closest faithful clone with targeted variations* — specify exact `requested_variations`.
3. **Tech Stack**: Language, frontend/backend frameworks, package manager, testing/linting tools *(or Let BTB decide)*.
4. **Software, Hosting & Free-Tier Infrastructure Matrix**: Present only slots this project needs using **live-verified** limits from `.btb/02_research/EVIDENCE.md` *(or Let BTB decide)*:

| Slot | Limits Verified Live | Proven Zero-Cost Candidates |
|---|---|---|
| Static / Frontend | Bandwidth, commercial rules, build mins | GitHub Pages, Cloudflare Pages, Vercel Hobby, Netlify Starter |
| Compute / Backend | Request caps, sleep/cold-starts, CPU time | Cloudflare Workers, local/Docker OSS, GitHub Actions, Fly/Render free |
| Database | Storage/row caps, pause rules, egress | Local SQLite/IndexedDB, Cloudflare D1, Supabase Free, Neon Free, Turso |
| Secrets Manager | Identity/env caps, self-host option | Infisical Cloud Free (5 identities / 3 envs) or self-hosted, platform secrets |
| Storage / Media | GB stored, ops, egress | Cloudflare R2 free tier, GitHub Releases |
| Auth / Email / AI | MAUs, daily sends, RPM/RPD | OSS Auth.js, Cloudflare Email Routing, Resend free, Ollama / BYOK |

5. **Project Folder Structure & Architecture**: Show the proposed top-level directory tree and module boundaries (e.g., `src/`, `tests/`, or ICM layout for agent systems) so the user can customize *how* it's structured *(or Let BTB decide)*.
6. **Security & Secrets**: `Infisical` (`infisical run`), platform native secrets, gitignored `.env` + `.env.example`, or *Let BTB decide*.
7. **UI/UX & Brand Direction** *(skip if headless CLI/API)*: `DESIGN.md` aesthetic (`awesome-design-md`), curated non-slop registries (`shadcn/ui`, `daisyUI`, `BoardUI`, `RareUI`, `Magic UI`, `Aceternity UI`, `React Bits`, `assistant-ui`, `AI Elements`, `CopilotKit`), brand logo/favicon (`logo-design`), or *Let BTB decide*.
8. **Product Demo & Real Screenshots**: Walkthrough video (`product-demo-agent-toolkit` / Remotion / `archify`), real README screenshots (`readme-screenshots`), both, none, or *Let BTB decide*.
9. **GitHub & Publishing**: `confirm` *(default dry-run review)*, `auto` *(sanitize, audit & push automatically only if all checks pass)*, `local_only`, visibility (`public`/`private`), license, or *Let BTB decide*.

Save all answers to `.btb/03_blueprint_qna/BLUEPRINT_QNA.md`. In **Phase 4**, lock `.btb/CONSTRAINTS.json`, scaffold `.btb/04_contract_critic/TRACEABILITY.md`, auto-create phase subagents if selected, and run the cold **Critic Gate**.
