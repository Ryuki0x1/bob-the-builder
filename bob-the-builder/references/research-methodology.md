# Proven Software Research Methodology (Phase 2 & Phase 5 Spikes)

Never jump from a user prompt straight to code. Follow this evidence-first engineering research path and log every source URL + retrieval date in `.btb/02_research/EVIDENCE.md`.

## 1. Community & Primary-Source Tooling
- **Built-in Web Search / Fetch**: Use official docs, GitHub READMEs, release notes, and pricing pages as primary truth.
- **`agent-reach`** (`Panniantong/Agent-Reach`, when installed or available via `agent-reach doctor`): Zero-API-fee CLI/skill to read live discussions, GitHub issues, Reddit threads, X posts, and YouTube transcripts across 13+ platforms. Ideal for gathering **real developer reviews** and field-tested library gotchas without paid scraping APIs.
- **`research` skill** (when present in `.btb/SKILL_REGISTRY.json`): Dispatch a fresh background agent strictly enforcing primary-source verification.
- **`toolfolio.com`**: Search Toolfolio (`https://toolfolio.com`) whenever a project needs UI libraries, prototyping tools, AI components, or free/freemium developer SaaS comparisons.

## 2. Proven 4-Step Research Workflow

### Step A — Competitor & Market Feature Matrix
- Identify 2–4 leading products or OSS repos solving the same job.
- Separate **table-stakes features** (expected by default) from **differentiators** (what actually makes v1 worth using).

### Step B — Real Review & Pain-Point Mining
- Search GitHub Issues, Reddit, Hacker News, and 1-star/2-star user reviews for those competitors and candidate libraries.
- Capture recurring failure modes (e.g., surprise paywalls, cold-start latency, abandoned maintainers, brittle auth flows) so BTB avoids repeating them.

### Step C — Build-vs-Buy-vs-OSS & Free-Tier Verification
- For every infrastructure slot (hosting, DB, auth, secrets, email, AI, UI):
  - Compare OSS libraries vs. managed free tiers against the user's `budget.mode`.
  - Read live official pricing/limits pages—never trust blog summaries older than 6 months or memorized quotas.

### Step D — Time-Boxed Architecture Spikes (Phase 5)
- Before committing production code around the highest-risk unknown (new SDK, streaming runtime, auth callback, DB query latency):
  - Run a small, isolated spike (`prototype` skill if installed) to prove the integration works with live packages/APIs.
  - Discard throwaway spike code and capture the verified pattern in `.btb/05_architecture/SKILL_NOTES.md` and `.btb/05_architecture/DECISIONS.md`.
