# Context-Driven Activation & Skill Selection Matrix

Never load every phase or force every skill onto a project. In **Phase 4** (after Pre-Research Q&A, Deep Research, and Post-Research Q&A), classify the project's `archetype` and activate **only** the phases, skills, and subagent workers that fit. Record the choices in `.btb/CONSTRAINTS.json -> execution_plan` and `orchestration`.

## 1. Project Archetype Activation Matrix

| Project Archetype | Always Active Phases | Conditionally Active Phases | Typical Context-Matched Skills (Optional) | Usually Skipped (Unless Requested) |
|---|---|---|---|---|
| **CLI / Local Script / Library** | `0, 1, 2, 3, 4, 5, 6, 7, 11` | `8` (only if API keys/auth exist), `10` (terminal demo only if requested) | `research`, `tdd`, `code-review`, `readme-skill`, `archify` (diagram) | `awesome-design-md`, `shadcn/ui`, `RareUI`, `readme-screenshots`, `product-demo-agent-toolkit` |
| **Backend API / Pipeline / Worker** | `0, 1, 2, 3, 4, 5, 6, 7, 8, 11` | `10` (`archify` explainer only if requested) | `agent-reach`, `domain-modeling`, `prototype`, `tdd`, `infisical`, `security-audit`, `cloudflare`/`workers-*`, `archify`, `readme-skill` | UI component registries, `ui-ux-pro-max`, `unslop`, `product-demo-agent-toolkit` |
| **Web App / SaaS / Dashboard** | `0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11` | `10` (screenshots or walkthrough demo if opted in) | `agent-reach`, `toolfolio.com`, `awesome-design-md`, `shadcn/ui` or `daisyUI`, `BoardUI`, `ui-ux-pro-max`, `unslop`, `logo-design`, `infisical`, `readme-screenshots`, `product-demo-agent-toolkit`, `readme-skill` | `mcpfs` (unless Linux MCP stack) |
| **AI Agent / Chat / Copilot App** | `0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11` | `10` (demo video/screenshots when UI exists) | `assistant-ui` / `AI Elements` / `CopilotKit`, `infisical`, `security-audit`, `awesome-design-md`, `icm-architect`, `prototype` | Landing-page animation kits if pure internal workspace |
| **Landing Page / Static Showcase** | `0, 1, 2, 3, 4, 5, 6, 7, 9, 11` | `8` (skip if static with zero auth/keys/forms), `10` | `awesome-design-md`, `RareUI` / `Magic UI` / `Aceternity UI` / `React Bits`, `logo-design`, `unslop`, `web-perf`, `readme-screenshots` | Heavy backend DB/workers, `infisical` (if zero secrets) |
| **Agent Workspace / ICM / Knowledge System** | `0, 1, 2, 3, 4, 5, 6, 7, 11` | `8` (if credentials/APIs exist), `10` (`archify` explainer) | `icm-architect`, `writing-for-agents`, `mcpfs` (Linux+trusted MCP only), `domain-modeling`, `archify`, `readme-skill` | Frontend UI registries, `product-demo-agent-toolkit` |

## 2. Per-Skill Activation Triggers (Zero Mandatory Bloat)

| Skill / Tool | Activate ONLY When... | Skip When... |
|---|---|---|
| `agent-reach` | Community reviews, GitHub issues, Reddit/X/YouTube benchmarks matter and tool is installed | Official docs alone suffice or tool is absent |
| `toolfolio.com` | Discovering/comparing external SaaS, AI UI tools, or free/freemium alternatives | Stack is already constrained by user |
| `icm-architect` | Designing multi-phase agent pipelines, structured workspaces, or reorganizing messy repos | Small single-purpose script/app |
| `openai/mcpfs` | Running on Linux/container with many trusted MCP servers causing context bloat | Running on Windows/macOS or non-MCP projects |
| `infisical` | Project handles API keys, OAuth secrets, DB URLs, or multi-env (`dev`/`staging`/`prod`) deployments | Zero-secret static site or pure local offline CLI |
| `awesome-design-md` / `impeccable` | Project renders HTML/CSS/React/mobile UI | Pure headless CLI, backend API, or library |
| `assistant-ui` / `AI Elements` / `CopilotKit` | UI includes AI chat, streaming tool calls, agent workflows, or copilot panels | Standard non-AI CRUD/marketing app |
| `shadcn/ui` / `daisyUI` / `BoardUI` | Building general web apps, forms, tables, or data dashboards | Pure marketing animation hero or headless code |
| `RareUI` / `Magic UI` / `Aceternity UI` / `React Bits` | Landing pages or apps needing intentional motion/signature micro-interactions | Dense utilitarian admin or CLI/API |
| `logo-design` | Project needs a brand mark, app icon, or `favicon.ico` suite (and no user logo exists) | Internal throwaway tool or user already supplied brand assets |
| `readme-screenshots` | Project has a visual UI (web, extension, Android, iOS, Flutter) for README showcase | Headless library/API without UI |
| `product-demo-agent-toolkit` / `Remotion` | User opted into a product walkthrough video in Phase 3 | User declined video demo or non-visual project |
| `readme-skill` pattern | Publishing/documenting any repo (`README.md`) tailored to project personality | User explicitly opted out of docs |

## 3. Anti-Hallucination & Evidence Protocol

1. **Claim Tagging**:
   - `[OBS]` — Observed directly in a file read or command/test run in this session.
   - `[SRC:<url>]` — Verified against live official documentation logged in `.btb/02_research/EVIDENCE.md`.
   - `[UNVERIFIED]` — Not yet checked. **Never** promote `[UNVERIFIED]` claims into architecture, `CONSTRAINTS.json`, or `README.md`.
2. **Requirement Traceability (`.btb/04_contract_critic/TRACEABILITY.md`)**:
   - Every user requirement (`REQ-01`...) and constraint (`CON-01`...) lists a concrete verification method and remains `PENDING` until Phase 7/11 fills in `[OBS]` proof.
3. **Cold Verification Separation**:
   - Phase 7 QA runs independently after the final edit in Phase 6, verifying happy paths, error paths, and constraint compliance.
4. **Honest Stop on Missing Toolchains**:
   - If `agy`, `codex`, `claude`, `gemini`, `gh`, `infisical`, `playwright`, `adb`, or `xcode` is missing, report the exact gap and fix—never fake execution.
