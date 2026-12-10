# Sector Brain: Deep Research, Skill Radar & Evidence Verification (`research-eval`)

Activate during Phase 2 research, competitive evaluation, stack/SaaS selection, or unfamiliar API integration.

## 1. Primary-Source Zero-Hallucination Standard
- Never cite memorized pricing, free-tier quotas, API endpoints, or package versions.
- Verify live official documentation, GitHub READMEs, and pricing pages, logging URL + retrieval date + summary into `02_research/EVIDENCE.md`.
- Enforce claim tags: `[OBS]` (directly observed in file/tool output), `[SRC:<url>]` (verified live official source), `[UNVERIFIED]` (must resolve before Phase 6/11).

## 2. 4-Step Engineering & Ecosystem Research Loop
1. **Competitor & Workflow Matrix**: Analyze 2–4 leading tools/OSS repos; separate table-stakes features from true differentiators.
2. **Real Pain-Point Mining**: Check GitHub Issues, Reddit, Hacker News, and 1–2 star reviews (`agent-reach` / web search) to catch hidden paywalls, cold starts, rate limits, or auth traps early.
3. **Skill, Account & MCP Radar**:
   - Run `python <skill_dir>/scripts/btb_radar.py --workspace . --archetype <archetype> --search-remote "<query>"`.
   - Also check Antigravity Marketplace (`search_marketplace`) and `toolfolio.com` when comparing SaaS/UI tools.
   - **Trust Gate**: Vet third-party skills by official org provenance (`anthropics`, `vercel-labs`, `n8n-io`, `integromat`, `trailofbits`, `infisical`) and adoption (`>= 1,000` installs); inspect `SKILL.md` and scripts before installing or executing.
4. **Live Free-Tier & Build-vs-Buy Verification**: Build an exact infrastructure slot table (Hosting, Compute, DB, Secrets, Storage, Auth/Email/AI) matched to `budget.mode` before Phase 3 Blueprint Q&A.
