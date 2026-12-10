# Proven Software, Connectivity & Ecosystem Research (Phase 2 & Phase 5 Spikes)

Never jump from a user prompt straight to code or nodes. Follow this evidence-first research loop and log every primary URL + retrieval date in `02_research/EVIDENCE.md`.

## 1. Community, Skill Radar & Primary-Source Tooling
- **Built-in Web Search / Fetch**: Official docs, GitHub READMEs, release notes, and live pricing pages are primary truth.
- **Skill, MCP & Account Radar (`btb_radar.py` + `search_marketplace` + `list_plugin_accounts`)**:
  - Inspect local installed skills, local `mcp_config.json` servers, CLI tools (`gh`, `infisical`, `node`, etc.), and connected plugin accounts.
  - Search Antigravity Marketplace (`search_marketplace`) for partner/official plugins (`n8n-skills`, `superpowers`, `sonarqube`, `harness-antigravity`, `clerk`, etc.).
  - Search `skills.sh` (`btb_radar.py --search-remote "<query>"`) and vet by official org provenance + adoption (`>= 1,000` installs); always inspect third-party `SKILL.md` and scripts before installing, and queue high-value matches as **recommended defaults** for Phase 3 Blueprint Q&A approval before building.
- **`agent-reach`** (when installed): Zero-API-fee reader for GitHub Issues, Reddit, Hacker News, and real developer reviews.
- **`toolfolio.com`**: Compare UI libraries, prototyping tools, and free/freemium developer SaaS slots.

## 2. Proven 5-Step Research Workflow

### Step A — Competitor & Workflow Matrix
- Identify 2–4 leading products, workflow architectures, or OSS repos solving the job. Separate table-stakes features from v1 differentiators.

### Step B — Real Review & Pain-Point Mining
- Search GitHub Issues, Reddit, HN, and 1–2 star reviews for recurring traps (surprise paywalls, webhook payload/timeout caps, cold starts, brittle OAuth refresh, rate limits).

### Step C — Connectivity, Deployment & MCP Audit *(Mandatory for Integrations/SaaS)*
- Compare hosting/execution targets live (e.g., n8n Cloud vs. self-hosted Docker/Fly/Render vs. Make.com vs. Cloudflare Workers) against budget, latency, static IP, and retry constraints.
- Verify whether target platforms expose official MCP servers (`Stdio` or `Streamable HTTP`; note Antigravity bridges legacy SSE via `mcp-remote`) and check account/environment requirements.

### Step D — Build-vs-Buy-vs-OSS & Free-Tier Verification
- Verify live official limits for every active slot (Hosting, Compute, DB/Idempotency, Secrets/Infisical, Storage, Auth/Email/AI) matching `budget.mode`.

### Step E — Time-Boxed Architecture Spikes (Phase 5)
- Prove the riskiest integration unknown (webhook HMAC verification, streaming runtime, OAuth flow, SDK call) in a small throwaway spike, discard scratch spike code, and record verified patterns in `05_architecture/SKILL_NOTES.md` and `DECISIONS.md`.
