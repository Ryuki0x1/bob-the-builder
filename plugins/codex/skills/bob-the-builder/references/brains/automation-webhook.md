# Sector Brain: Automation, Webhooks & Platform Integrations (`automation-webhook`)

Activate for `n8n`, `Make.com`, `Zapier`, webhook handlers, event pipelines, and multi-SaaS API integrations.

## 1. Mandatory Connectivity & Deployment Intake (Before Building)
Ask/verify question-wise (offering *"Let BTB decide"* on each) and log live facts in `02_research/EVIDENCE.md`:
1. **Workflow Topology**: Trigger (webhook, cron, queue, event stream), transforms/AI nodes, external API calls, branching, human approvals, and sinks.
2. **Where to Deploy**: Compare options live against budget/volume/latency/static-IP needs:
   - *n8n*: n8n Cloud vs. self-hosted Docker (`Railway`, `Render`, `Fly.io`, VPS with Caddy/Nginx + Postgres/Redis queue mode).
   - *Make.com*: Free/Core/Pro scenario operations, execution timeout caps, and webhook rate limits.
   - *Code Workers*: Cloudflare Workers / FastAPI / Node worker when deterministic CI/CD, custom auth, or `$0` high-throughput scaling beats visual nodes.
3. **Which Accounts & Environments**: Check `list_plugin_accounts` and ask the user explicitly which orgs/accounts (`dev`/`staging`/`prod`, personal vs. work GitHub, Infisical org, n8n instance URL, Make team, OAuth apps) to bind—never invent account choices.
4. **MCP Server & Skill Discovery**:
   - Check connected MCPs (`btb_radar.py`) -> Antigravity Marketplace (`n8n-skills`, `zapier`, `whenever`) -> `skills.sh` (`n8n-io/skills@n8n-workflow-lifecycle-official`, `czlonkowski/n8n-skills@n8n-workflow-patterns`, `integromat/make-skills@make-mcp-reference`).
   - **Antigravity Transport Check**: Antigravity supports `Stdio` and `Streamable HTTP` (`/mcp`); if an upstream MCP server only speaks legacy HTTP+SSE (`/sse`), configure a stdio bridge (`mcp-remote`) instead of direct SSE URL.

## 2. Production Webhook & Integration Security Floor
Every publicly exposed webhook or integration must enforce:
1. **Non-Guessable Endpoints + HTTPS Only**: Use UUID/cryptographic paths over TLS; optional proxy IP allowlist for known senders (Stripe, GitHub, Shopify).
2. **Raw-Body HMAC Signature Verification**: Verify signatures (`X-Hub-Signature-256`, `Stripe-Signature`, etc.) against the **exact raw request bytes** (in n8n enable raw body capture; never hash re-serialized JSON) using constant-time comparison (`crypto.timingSafeEqual` / `hmac.compare_digest`).
3. **Replay Attack Protection**: Require and validate a signed timestamp/nonce header within a bounded window (default `<= 300` seconds).
4. **Idempotency Store (At-Least-Once Delivery)**: Deduplicate `event_id` / delivery UUID (or payload SHA-256) against Postgres/Redis/KV/Make Data Store with TTL before side effects; return `200 OK` safely on duplicates.
5. **Retries, Backoff & Dead-Letter Queue (DLQ)**: Respond fast (`200`/`202` before heavy downstream calls when async is viable), retry transient `429`/`5xx` with exponential backoff + jitter, and route terminal failures to an error workflow / DLQ alert (`Slack`, email, DB table) with payload replay instructions.
6. **Zero Hardcoded Secrets in Exports**: Store tokens in Infisical (`@infisical/mcp` / `$env`) or platform credential vaults; scrub credential IDs/tokens before committing workflow JSON exports.

## 3. Capable-Employee Customizability
- Separate workflow exports (`workflows/*.json`), config mappings (`config/routes.json`), schema validators, and custom code nodes into versioned files with `docs/RUNBOOK.md` covering credential wiring, webhook secret rotation, and DLQ replay.
